from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response, JSONResponse
from typing import Optional
import uvicorn
import base64
import io
import shadow_engine
from rembg import remove 

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"status": "ok", "message": "Shadow Generator Backend Running"}

@app.post("/generate_shadow")
async def generate_shadow(
    foreground: UploadFile = File(...),
    background: UploadFile = File(...),
    depth: Optional[UploadFile] = File(None),
    angle: float = Form(...),
    elevation: float = Form(...),
    opacity: float = Form(0.6),
    scale: float = Form(0.5)
):
    try:
        fg_bytes = await foreground.read()
        bg_bytes = await background.read()
        depth_bytes = await depth.read() if depth else None
        
        fg_img = shadow_engine.load_image_from_bytes(fg_bytes)
        
        needs_rembg = False
        if fg_img.shape[2] == 3: 
            needs_rembg = True
        elif fg_img.shape[2] == 4:
            if fg_img[:, :, 3].min() == 255:
                needs_rembg = True
        
        if needs_rembg:
            print("Auto-removing background...")
            fg_bytes = remove(fg_bytes)

        composite, shadow, mask = shadow_engine.process_shadow(
            fg_bytes, bg_bytes, depth_bytes, angle, elevation, opacity, scale
        )
        
        composite, shadow, mask = shadow_engine.process_shadow(
            fg_bytes, bg_bytes, depth_bytes, angle, elevation, opacity, scale
        )
        
        return JSONResponse({
            "composite": base64.b64encode(composite).decode('utf-8'),
            "shadow": base64.b64encode(shadow).decode('utf-8'),
            "mask": base64.b64encode(mask).decode('utf-8')
        })
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JSONResponse({"error": str(e)}, status_code=500)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
