"""Exporte 8 images verticales par exercice depuis les clips source.

Important : ce pipeline prépare les poses et les fichiers PNG. Il ne transforme
pas les modèles des vidéos sources en un personnage 3D unique. Pour ce résultat,
il faut le GLB riggé décrit dans mannequin.json et des animations compatibles.
"""
import argparse
import json
import os
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
WIDTH, HEIGHT = 1080, 1920


def fit_vertical(frame):
    """Resize/crop to 9:16 without stretching the source."""
    h, w = frame.shape[:2]
    target_ratio = WIDTH / HEIGHT
    ratio = w / h
    if ratio > target_ratio:
        new_w = round(h * target_ratio)
        x = (w - new_w) // 2
        frame = frame[:, x:x + new_w]
    else:
        new_h = round(w / target_ratio)
        y = (h - new_h) // 2
        frame = frame[y:y + new_h, :]
    return cv2.resize(frame, (WIDTH, HEIGHT), interpolation=cv2.INTER_AREA)


def export_one(exercise, destination):
    source = ROOT / "clips" / (exercise["source_clip"] + ".mp4")
    if not source.is_file():
        raise FileNotFoundError(f"Clip source absent : {source}")

    cap = cv2.VideoCapture(str(source))
    count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if count < 1:
        cap.release()
        raise RuntimeError(f"Clip illisible : {source}")

    # Échantillonnage régulier, en évitant les toutes premières/dernières images.
    positions = np.linspace(0.08, 0.92, exercise["frames"])
    out_dir = destination / exercise["slug"]
    out_dir.mkdir(parents=True, exist_ok=True)

    for index, fraction in enumerate(positions, start=1):
        cap.set(cv2.CAP_PROP_POS_FRAMES, min(count - 1, round(fraction * (count - 1))))
        ok, frame = cap.read()
        if not ok:
            cap.release()
            raise RuntimeError(f"Impossible de lire la frame {index} de {source.name}")
        frame = cv2.cvtColor(fit_vertical(frame), cv2.COLOR_BGR2RGB)
        Image.fromarray(frame).save(out_dir / f"{index:02d}.png", optimize=True)

    cap.release()
    return out_dir


def main():
    parser = argparse.ArgumentParser(description="Exporte 8 PNG verticaux par exercice.")
    parser.add_argument("--output", default=str(ROOT / "sortie-mannequin"))
    parser.add_argument("--only", help="Slug d'exercice, par exemple 01-squat")
    args = parser.parse_args()

    manifest = json.loads((ROOT / "mannequin.json").read_text(encoding="utf-8"))
    output = Path(args.output)
    exercises = manifest["exercises"]
    if args.only:
        exercises = [e for e in exercises if e["slug"] == args.only]
        if not exercises:
            parser.error(f"Exercice inconnu : {args.only}")

    for exercise in exercises:
        folder = export_one(exercise, output)
        print(f"{exercise['slug']} : {exercise['frames']} PNG -> {folder}")


if __name__ == "__main__":
    main()
