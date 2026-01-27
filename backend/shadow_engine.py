import cv2
import numpy as np
from typing import Optional, Tuple

def load_image_from_bytes(image_bytes: bytes) -> np.ndarray:
    nparr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_UNCHANGED)
    return img

def ensure_alpha(img: np.ndarray) -> np.ndarray:
    if img.shape[2] == 3:
        b, g, r = cv2.split(img)
        alpha = np.ones(b.shape, dtype=b.dtype) * 255
        img = cv2.merge((b, g, r, alpha))
    return img

def get_pivot_point(mask: np.ndarray) -> Tuple[int, int]:
    ys, xs = np.nonzero(mask)
    if len(ys) == 0:
        return mask.shape[1] // 2, mask.shape[0] 
    
    min_x, max_x = np.min(xs), np.max(xs)
    max_y = np.max(ys)
    
    return (min_x + max_x) // 2, max_y

def calculate_shadow_transform(
    img_shape: Tuple[int, int], 
    pivot: Tuple[int, int], 
    angle_deg: float, 
    elevation_deg: float
) -> np.ndarray:

    shadow_angle_rad = np.deg2rad(angle_deg + 180) 
    elevator_rad = np.deg2rad(elevation_deg)
    length_factor = 1.0 / np.tan(max(elevator_rad, 0.1))
    
    h, w = img_shape[:2]
    px, py = pivot
    
    shadow_len_px = h * 0.5 * length_factor
    
    target_x = px + shadow_len_px * np.cos(shadow_angle_rad)
    target_y = py + shadow_len_px * np.sin(shadow_angle_rad)
    
    src_pts = np.float32([
        [px, py],              
        [px, py - 100],       
        [px + 100, py]        
    ])
    
    shadow_head_x = px + (shadow_len_px * np.cos(shadow_angle_rad)) * (100.0 / (h * 0.5))
    shadow_head_y = py + (shadow_len_px * np.sin(shadow_angle_rad)) * (100.0 / (h * 0.5))
    
    dst_pts = np.float32([
        [px, py],
        [shadow_head_x, shadow_head_y],
        [px + 100, py]  
    ])

    M = cv2.getAffineTransform(src_pts, dst_pts)
    return M

def generate_shadow_mask(
    mask: np.ndarray, 
    pivot: Tuple[int, int], 
    angle: float, 
    elevation: float
) -> np.ndarray:
    
    h, w = mask.shape
    M = calculate_shadow_transform((h, w), pivot, angle, elevation)
    
    shadow = cv2.warpAffine(mask, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    
    return shadow

def apply_variable_blur(shadow_mask: np.ndarray, pivot: Tuple[int, int]) -> np.ndarray:
    h, w = shadow_mask.shape
    
    y_grid, x_grid = np.indices((h, w))
    dist_sq = (x_grid - pivot[0])**2 + (y_grid - pivot[1])**2
    max_dist = np.sqrt(h**2 + w**2)
    dist_map = np.sqrt(dist_sq) / (max_dist * 0.5) 
    dist_map = np.clip(dist_map, 0, 1)
    
    k1 = 3   
    k2 = 15  
    k3 = 45  
    
    b1 = cv2.GaussianBlur(shadow_mask, (k1, k1), 0)
    b2 = cv2.GaussianBlur(shadow_mask, (k2, k2), 0)
    b3 = cv2.GaussianBlur(shadow_mask, (k3, k3), 0)
    
    b1n = b1.astype(np.float32)
    b2n = b2.astype(np.float32)
    b3n = b3.astype(np.float32)
    
    mask_1_2 = np.clip(dist_map / 0.2, 0, 1) 
    mask_2_3 = np.clip((dist_map - 0.2) / 0.5, 0, 1) 
    
    out = np.zeros_like(b1n)
    
    region1 = dist_map < 0.2
    factor1 = dist_map[region1] / 0.2
    out[region1] = b1n[region1] * (1 - factor1) + b2n[region1] * factor1
    
    region2 = dist_map >= 0.2
    factor2 = (dist_map[region2] - 0.2) / 0.8
    factor2 = np.clip(factor2, 0, 1)
    out[region2] = b2n[region2] * (1 - factor2) + b3n[region2] * factor2
    
    return out.astype(np.uint8)

def apply_depth_displacement(
    shadow_mask: np.ndarray,
    depth_map: np.ndarray,
    pivot: Tuple[int, int],
    angle: float,
    elevation: float
) -> np.ndarray:

    h, w = shadow_mask.shape
    
    depth_resized = cv2.resize(depth_map, (w, h))
    
    depth_norm = depth_resized.astype(np.float32) / 255.0
    
    grid_y, grid_x = np.mgrid[0:h, 0:w].astype(np.float32)
    
    depth_norm = cv2.GaussianBlur(depth_norm, (21, 21), 0)
    
    shad_angle_rad = np.deg2rad(angle + 180)
    dx = np.cos(shad_angle_rad)
    dy = np.sin(shad_angle_rad)
    
    strength = 30.0 
    
    displacement = (1.0 - depth_norm) * strength
    
    map_x = (grid_x - displacement * dx).astype(np.float32)
    map_y = (grid_y - displacement * dy).astype(np.float32)
    
    displaced_shadow = cv2.remap(
        shadow_mask, 
        map_x, 
        map_y, 
        interpolation=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=0
    )

    
    return displaced_shadow


def process_shadow(
    fg_bytes: bytes,
    bg_bytes: bytes,
    depth_bytes: Optional[bytes],
    angle: float,
    elevation: float,
    opacity: float = 0.6,
    scale: float = 0.5 
) -> Tuple[bytes, bytes, bytes]:
    
    fg = load_image_from_bytes(fg_bytes)
    bg = load_image_from_bytes(bg_bytes)
    
    max_dim = 1200
    h, w = bg.shape[:2]
    if max(h, w) > max_dim:
        scale_ratio = max_dim / max(h, w)
        new_w = int(w * scale_ratio)
        new_h = int(h * scale_ratio)
        bg = cv2.resize(bg, (new_w, new_h), interpolation=cv2.INTER_AREA)
    
    fg = ensure_alpha(fg)
    bg = ensure_alpha(bg) 
    
    bg_h, bg_w = bg.shape[:2]
    fg_h, fg_w = fg.shape[:2]
    
    if scale > 0:
        target_h = bg_h * scale
        resize_factor = target_h / fg_h
        fg = cv2.resize(fg, None, fx=resize_factor, fy=resize_factor)
        fg_h, fg_w = fg.shape[:2]
    
    offset_x = (bg_w - fg_w) // 2
    offset_y = (bg_h - fg_h) - 50 
    
    fg_alpha = fg[:, :, 3]
    
    pivot_local = get_pivot_point(fg_alpha)
    
    pivot_global = (pivot_local[0] + offset_x, pivot_local[1] + offset_y)
    
    shadow_canvas_mask = np.zeros((bg_h, bg_w), dtype=np.uint8)
    
    y1, y2 = max(0, offset_y), min(bg_h, offset_y + fg_h)
    x1, x2 = max(0, offset_x), min(bg_w, offset_x + fg_w)
    
    fg_y1, fg_y2 = max(0, -offset_y), min(fg_h, fg_h - (offset_y + fg_h - bg_h))
    fg_x1, fg_x2 = max(0, -offset_x), min(fg_w, fg_w - (offset_x + fg_w - bg_w))
    
    if (y2 > y1) and (x2 > x1):
        shadow_canvas_mask[y1:y2, x1:x2] = fg_alpha[fg_y1:fg_y2, fg_x1:fg_x2]
    
    full_h, full_w = shadow_canvas_mask.shape
    
    processing_scale = 0.4 
    
    small_w = int(full_w * processing_scale)
    small_h = int(full_h * processing_scale)
    
    if small_w < 100 or small_h < 100:
        processing_scale = 1.0
        small_w, small_h = full_w, full_h
    
    mask_small = cv2.resize(shadow_canvas_mask, (small_w, small_h), interpolation=cv2.INTER_AREA)
    
    p_x, p_y = pivot_global
    pivot_small = (int(p_x * processing_scale), int(p_y * processing_scale))
    
    raw_shadow_small = generate_shadow_mask(mask_small, pivot_small, angle, elevation)
    
    if depth_bytes is not None:
        try:
            depth_map = load_image_from_bytes(depth_bytes)
            if len(depth_map.shape) == 3:
                depth_map = cv2.cvtColor(depth_map, cv2.COLOR_BGR2GRAY)
            
            raw_shadow_small = apply_depth_displacement(raw_shadow_small, depth_map, pivot_small, angle, elevation)
        except Exception as e:
            print(f"Error applying depth map: {e}")
            pass
    
    realistic_shadow_small = apply_variable_blur(raw_shadow_small, pivot_small)
    
    realistic_shadow = cv2.resize(realistic_shadow_small, (full_w, full_h), interpolation=cv2.INTER_LINEAR)

    shadow_layer = np.zeros((bg_h, bg_w, 4), dtype=np.uint8)
    shadow_layer[:, :, 0:3] = 0 
    shadow_layer[:, :, 3] = (realistic_shadow * opacity).astype(np.uint8)
    
    result = bg.astype(np.float32)
    
    s_alpha = shadow_layer[:, :, 3] / 255.0
    for c in range(3):
        result[:, :, c] = result[:, :, c] * (1 - s_alpha) + 0 * s_alpha

    fg_full = np.zeros((bg_h, bg_w, 4), dtype=np.uint8)
    if (y2 > y1) and (x2 > x1):
        fg_full[y1:y2, x1:x2] = fg[fg_y1:fg_y2, fg_x1:fg_x2]
        
    f_alpha = fg_full[:, :, 3] / 255.0
    for c in range(3):
        result[:, :, c] = result[:, :, c] * (1 - f_alpha) + fg_full[:, :, c] * f_alpha
        
    result_bytes = cv2.imencode('.png', result)[1].tobytes()
    shadow_bytes = cv2.imencode('.png', shadow_layer)[1].tobytes()
    mask_bytes = cv2.imencode('.png', realistic_shadow)[1].tobytes()
    
    return result_bytes, shadow_bytes, mask_bytes
