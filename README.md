# Realistic Shadow Generator

This is a project I built to solve the problem of "fake-looking" shadows in image composition. My goal was to create realistic, physically-based shadows that actually react to the 3D environment, rather than just using a simple drop-shadow or blur.

## Features I Implemented

### 1. Realistic Physics
I wrote the core logic to simulate a real light source. You can control the Angle (0–360°) and Elevation (0–90°) in real-time. I also made sure the shadow fades out (soft falloff) as it gets further from the object, which creates a much more natural "contact shadow" effect.

### 2. Depth Map Integration (3D Distortion)
This is the coolest part of the project. I added support for Depth Maps, meaning the shadow isn't just flat.
- If you upload a depth map, I use it to calculate the "height" of the background surface.
- The shadow actually "bends" over obstacles. For example, if there's a staircase, my code detects the depth change and shifts the shadow pixels to match the steps.

### 3. Performance Optimization
Processing high-res images with complex computer vision math can be slow, so I optimized the pipeline.
- I implemented a "Low-Res Processing" technique.
- My code downscales the shadow calculation to 40% resolution, does the heavy math (warp + blur), and then upscales it back to HD.
- This cuts processing time in half while keeping the final image crisp.

---

## Technical Details

- **Backend**: Python (FastAPI) handling the Computer Vision logic with OpenCV and NumPy.
- **Frontend**: React (TypeScript + Vite) for the interactive UI.
- **Auto-Masking**: I integrated `rembg` so users can upload raw JPEGs, and my app will automatically remove the background for them.

## How to Run My Code

**1. Backend**
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python main.py
```

**2. Frontend**
```bash
cd frontend
npm install
npm run dev
```

Check out `outputs/` to see the generated results!