# Realistic Shadow Generator

This is a full-stack project that generates realistic shadows when placing a foreground subject onto a background image. The shadow is created based on light direction and elevation, so it looks natural instead of a simple blur or drop-shadow.

## What this project does

- Takes a foreground image (subject cutout)
- Takes a background image
- (Optional) Uses a depth map
- Generates a realistic contact shadow under the subject
- Outputs:
  - Final composite image
  - Shadow-only image (for debugging)
  - Shadow mask (for debugging)

## Main Features

- Light Direction Control  
  Light angle (0–360°) and elevation (0–90°) control where the shadow goes and how long it is.

- Contact Shadow  
  The shadow is darkest and sharp near the feet and fades as it moves away.

- Realistic Shadow Shape  
  The shadow matches the actual silhouette of the subject, not a fake oval or CSS drop-shadow.

- Soft Shadow Falloff  
  Blur and opacity increase gradually as the shadow extends, making it look natural.

- Auto Background Removal  
  If the foreground image does not have transparency, the background is automatically removed using `rembg`.

- Web Interface  
  A simple React UI where you can adjust light angle and elevation in real time.

## Tech Stack

- Backend: Python (FastAPI, OpenCV, NumPy)
- Frontend: React (TypeScript, Vite, Tailwind CSS)

## How to Run

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python main.py

cd frontend
npm install
npm run dev
```

## Testing

There are sample images in the `test_assets/` folder which I took from the given github repo: https://github.com/amcnyusa/Shadow-Files
- `foreground.jpg` (Subject)
- `background.jpg` (Background)

The generated results will appear in the `outputs/` folder.