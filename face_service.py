import cv2
from insightface.app import FaceAnalysis
import numpy as np


def load_face_model() -> FaceAnalysis:
  app = FaceAnalysis(name="buffalo_l", providers=["CPUExecutionProvider"])
  app.prepare(ctx_id=0, det_size=(640, 640))
  return app


def extract_embedding(app: FaceAnalysis, image_path: str) -> list[float] | None:
  img = cv2.imread(image_path)
  if img is None:
    return None
  faces = app.get(img)
  if not faces:
    return None
  emb = faces[0].embedding.astype(float)
  norm = np.linalg.norm(emb)
  if norm == 0:
    return None
  return (emb / norm).tolist()


def cosine_similarity(a: list[float], b: list[float]) -> float:
  va = np.array(a, dtype=float)
  vb = np.array(b, dtype=float)
  denom = np.linalg.norm(va) * np.linalg.norm(vb)
  if denom == 0:
    return 0.0
  return float(np.dot(va, vb) / denom)


def identify_person(
    app: FaceAnalysis,
    image_path: str,
    known_faces: list[tuple[str, list[float]]],
    threshold: float = 0.45,
) -> str:
  query_emb = extract_embedding(app, image_path)
  if query_emb is None:
    return "no_face"

  best_name = "visitor"
  best_score = -1.0

  for name, known_emb in known_faces:
    score = cosine_similarity(query_emb, known_emb)
    if score > best_score:
      best_score = score
      best_name = name

  return best_name if best_score >= threshold else "visitor"
