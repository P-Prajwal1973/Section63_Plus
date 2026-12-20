# Dataset Preparation — FaceForensics++ (C23)

This standalone research utility turns raw FaceForensics++ videos into cropped
face images for the image-classifier experiments. It is not part of the
integrated video-upload API.

## 1. Install dependencies

From the repository root:

```powershell
cd detection-model\data_prep
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

On macOS/Linux, use the equivalent `python3 -m venv .venv`,
`.venv/bin/python` commands.

If you have an NVIDIA GPU, install the CUDA-enabled build of PyTorch from
https://pytorch.org/get-started/locally/ for your system. The script uses the
GPU when available; CPU-only face detection is noticeably slower.

## 2. Run on a small subset first

Do not process the full dataset on the first run. Start with about 20 real and
20 fake videos:

```bash
# Real videos
python prepare_dataset.py \
    --input_dir /path/to/FaceForensics++_C23/original_sequences/youtube/c23/videos \
    --output_dir ./processed_dataset \
    --label real \
    --max_videos 20 \
    --frames_per_video 10

# Fake videos (Deepfakes method)
python prepare_dataset.py \
    --input_dir /path/to/FaceForensics++_C23/manipulated_sequences/Deepfakes/c23/videos \
    --output_dir ./processed_dataset \
    --label fake \
    --max_videos 20 \
    --frames_per_video 10
```

In Windows PowerShell, use the backtick for line continuation or place each
command on one line.

The output layout is:

```text
processed_dataset/
    real/
        video1_frame0000.jpg
    fake/
        video2_frame0000.jpg
```

This layout works with `torchvision.datasets.ImageFolder`.

## 3. Sanity check before scaling up

- Open several crops and confirm they contain centered faces.
- Compare the printed “Faces saved” and “Frames with no face detected” counts.
- Investigate corrupted videos or a high no-face count before increasing the
  dataset size.

## 4. Scale up

Once the small run is correct, increase `--max_videos` and
`--frames_per_video`. For a more diverse fake set, repeat for Face2Face,
FaceSwap, and NeuralTextures.

## Notes

- Corrupted or very short videos are skipped with a warning.
- `--frames_per_video` controls the number of evenly sampled frames.
- `--face_size` defaults to 224 pixels.
- `processed_dataset/` and raw videos are generated or external data and are
  ignored by Git. Do not commit them.
- Use this directory's `requirements.txt` only for dataset preparation. The
  video API uses `backend/requirements.txt`.
