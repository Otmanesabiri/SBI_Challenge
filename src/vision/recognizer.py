"""MonumentRecognizer with optional CLIP integration.

Behavior:
- If `clip` and `torch` are installed, the recognizer will load a CLIP model
  and compute embeddings for the images under `data/monuments`. Embeddings are
  saved with `torch.save` to `models/monuments.pt` for faster startup.
- If CLIP is not available, the recognizer falls back to a lightweight
  filename-based heuristic so the project remains runnable.
"""
from pathlib import Path
from typing import List, Dict
import json
import logging

logger = logging.getLogger(__name__)


class MonumentRecognizer:
    """Reconnaissance de monuments, uses CLIP when available."""

    def __init__(self, dataset_path: str = None, model_name: str = "ViT-B/32"):
        # Determine project root
        project_root = Path(__file__).resolve().parent.parent.parent
        
        if dataset_path is None:
            dataset_path = project_root / "data" / "monuments"
            
        self.dataset_path = Path(dataset_path)
        self.model_name = model_name
        self.device = "cpu"
        self.clip_available = False
        self.model = None
        self.preprocess = None
        self.monument_db = {}

        # Try to import CLIP + torch
        try:
            import torch
            import clip

            self.torch = torch
            self.clip = clip
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
            logger.info(f"Loading CLIP model {model_name} on {self.device}")
            self.model, self.preprocess = clip.load(model_name, device=self.device)
            self.clip_available = True
        except Exception as e:
            logger.info(f"CLIP not available, falling back to heuristic recognizer: {e}")
            self.clip_available = False

        # load or build DB
        self._load_database()

    def index_monuments(self, dataset_path: str = None) -> int:
        """Index images in `data/monuments` computing embeddings when CLIP is available.

        Returns number of monuments indexed.
        """
        path = Path(dataset_path) if dataset_path else self.dataset_path
        monuments = {}

        if not path.exists():
            logger.warning("No monuments dataset found to index")
            return 0

        # CLIP path: compute embeddings per monument (average of images)
        if self.clip_available:
            for monument_dir in path.iterdir():
                if not monument_dir.is_dir():
                    continue
                embeddings = []
                extensions = ["*.jpg", "*.jpeg", "*.png", "*.webp"]
                image_files = []
                for ext in extensions:
                    image_files.extend(list(monument_dir.glob(ext)))
                
                for img in image_files:
                    try:
                        from PIL import Image
                        image = Image.open(img).convert("RGB")
                        image_tensor = self.preprocess(image).unsqueeze(0).to(self.device)
                        with self.torch.no_grad():
                            emb = self.model.encode_image(image_tensor)
                            emb = self.torch.nn.functional.normalize(emb, dim=-1)
                            embeddings.append(emb.cpu())
                    except Exception as e:
                        logger.debug(f"Skipping image {img}: {e}")

                if embeddings:
                    mean_emb = self.torch.stack(embeddings).mean(dim=0).squeeze(0)
                    monuments[monument_dir.name] = mean_emb
                    logger.info(f"Indexed {monument_dir.name} ({len(embeddings)} images)")
                else:
                    # No valid images found; try to create a text embedding from monument name/info
                    try:
                        info_file = monument_dir / "info.json"
                        monument_text = monument_dir.name
                        if info_file.exists():
                            try:
                                with open(info_file, "r", encoding="utf-8") as f:
                                    info = json.load(f)
                                    monument_text = info.get("name") or info.get("name_en") or monument_text
                            except Exception:
                                pass

                        tokenized = self.clip.tokenize([monument_text]).to(self.device)
                        with self.torch.no_grad():
                            text_emb = self.model.encode_text(tokenized)
                            text_emb = self.torch.nn.functional.normalize(text_emb, dim=-1)
                            monuments[monument_dir.name] = text_emb.cpu().squeeze(0)
                            logger.info(f"Indexed {monument_dir.name} via text embedding")
                    except Exception as e:
                        logger.debug(f"Failed to create text embedding for {monument_dir.name}: {e}")

            # save database
            self._save_database(monuments)
            self.monument_db = monuments
            return len(monuments)

        # fallback: load meta only
        for d in path.iterdir():
            if not d.is_dir():
                continue
            info_file = d / "info.json"
            if info_file.exists():
                try:
                    with open(info_file, "r", encoding="utf-8") as f:
                        info = json.load(f)
                        monuments[d.name] = info
                except Exception:
                    monuments[d.name] = {"name": d.name}
            else:
                monuments[d.name] = {"name": d.name}

        self.monument_db = monuments
        return len(monuments)

    def _save_database(self, db: Dict, path: str = "models/monuments.pt") -> None:
        """Save monument embeddings (torch tensors) or metadata depending on availability."""
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        if self.clip_available:
            try:
                # save torch tensors dict
                self.torch.save(db, str(p))
                logger.info(f"Saved embeddings to {p}")
                return
            except Exception as e:
                logger.warning(f"Failed to save embeddings with torch.save: {e}")

        # fallback: save JSON metadata
        try:
            serial = {k: v for k, v in db.items()}
            with open(p, "wb") as f:
                import pickle

                pickle.dump(serial, f)
            logger.info(f"Saved metadata to {p}")
        except Exception as e:
            logger.warning(f"Failed to save DB: {e}")

    def load_database(self, path: str = None) -> None:
        """Load saved database produced by `_save_database`."""
        if path is None:
             project_root = Path(__file__).resolve().parent.parent.parent
             path = str(project_root / "models" / "monuments.pt")
             
        p = Path(path)
        if not p.exists():
            logger.info("No saved monuments DB found. Indexing will be performed on demand or in background.")
            # Avoid blocking call to index_monuments() here
            return

        try:
            if self.clip_available:
                # Workaround for PyTorch 2.6+ weights_only=True default
                import torch
                original_load = torch.load
                def safe_load(*args, **kwargs):
                    if 'weights_only' not in kwargs:
                        kwargs['weights_only'] = False
                    return original_load(*args, **kwargs)
                torch.load = safe_load
                
                loaded = self.torch.load(str(p), map_location="cpu")
                
                # Restore original torch.load
                torch.load = original_load
                
                # ensure tensors on cpu
                self.monument_db = {k: v.cpu() if hasattr(v, "cpu") else v for k, v in loaded.items()}
                logger.info(f"Loaded embeddings for {len(self.monument_db)} monuments")
            else:
                import pickle

                with open(p, "rb") as f:
                    self.monument_db = pickle.load(f)
                logger.info(f"Loaded metadata for {len(self.monument_db)} monuments")
        except Exception as e:
            logger.warning(f"Failed to load monuments DB: {e}")
            self.monument_db = {}

    def _load_database(self):
        # attempt to load saved DB; fallback to dataset metadata
        try:
            # Determine project root for model path
            project_root = Path(__file__).resolve().parent.parent.parent
            model_path = project_root / "models" / "monuments.pt"
            self.load_database(path=str(model_path))
        except Exception:
            # If loading fails, we don't want to block startup with heavy indexing
            # unless explicitly requested. For now, we'll just log a warning.
            # The user can trigger indexing manually or we can do it in background.
            logger.warning("Failed to load database. Indexing skipped to prevent startup hang.")
            self.monument_db = {}

    def recognize(self, image_path: str, top_k: int = 5) -> List[Dict]:
        """Recognize a monument from an image file.

        If CLIP is available and embeddings are present, computes cosine similarities.
        Otherwise falls back to filename-based heuristic.
        """
        p = Path(image_path)
        if self.clip_available and self.monument_db:
            try:
                from PIL import Image

                image = Image.open(p).convert("RGB")
                image_tensor = self.preprocess(image).unsqueeze(0).to(self.device)
                with self.torch.no_grad():
                    query_emb = self.model.encode_image(image_tensor)
                    query_emb = self.torch.nn.functional.normalize(query_emb, dim=-1).cpu().squeeze(0)

                similarities = {}
                for monument_name, monument_emb in self.monument_db.items():
                    # monument_emb should be a tensor
                    try:
                        emb = monument_emb
                        if hasattr(emb, "unsqueeze"):
                            sim = float(self.torch.nn.functional.cosine_similarity(query_emb.unsqueeze(0), emb.unsqueeze(0)).item())
                        else:
                            sim = 0.0
                    except Exception:
                        sim = 0.0
                    similarities[monument_name] = sim

                sorted_results = sorted(similarities.items(), key=lambda x: x[1], reverse=True)[:top_k]
                results = []
                for monument, score in sorted_results:
                    results.append({"monument": monument, "score": float(score), "confidence": f"{score*100:.1f}%"})
                return results
            except Exception as e:
                logger.warning(f"CLIP recognition failed: {e}")

        # Fallback heuristic: check filename for known monument keys
        name = p.name.lower()
        results = []
        for key in self.monument_db.keys():
            score = 0.9 if key in name else 0.1
            results.append({"monument": key, "score": float(score), "confidence": f"{score*100:.1f}%"})
        results = sorted(results, key=lambda r: r["score"], reverse=True)[:top_k]
        return results


if __name__ == "__main__":
    r = MonumentRecognizer()
    print("Monuments loaded:", list(r.monument_db.keys()))
    for res in r.recognize("data/monuments/tour_eiffel/img_001.jpg"):
        print(res)
