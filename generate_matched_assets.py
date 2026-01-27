import cv2
import numpy as np
import os

def create_perfect_stairs_match(width=800, height=800, num_steps=5):
    # 1. Create the Visual "Stairs" (What the camera sees)
    visual = np.zeros((height, width, 3), dtype=np.uint8)
    
    # 2. Create the Depth Map (What the math sees)
    depth = np.zeros((height, width), dtype=np.uint8)
    
    step_height = height // num_steps
    
    for i in range(num_steps):
        y_start = i * step_height
        y_end = (i + 1) * step_height
        
        # --- VISUAL ---
        # Make steps alternate slightly in color so we can see them clearly
        if i % 2 == 0:
            color = (200, 200, 200) # Light Gray
        else:
            color = (150, 150, 150) # Dark Gray
            
        # Add a "riser" visualization? Just flat color for now.
        visual[y_start:y_end, :] = color
        
        # Add some texture/noise so it doesn't look like a solid block
        noise = np.random.randint(0, 30, (step_height, width, 3), dtype=np.uint8)
        visual[y_start:y_end, :] = cv2.add(visual[y_start:y_end, :], noise)
        
        # --- DEPTH ---
        # Steps go UP (away from camera? or towards?)
        # Let's say bottom of image is close (White), top is far (Black).
        # But stairs usually go UP.
        # Let's make: Bottom Step = Close (Bright), Top Step = Far (Dark)
        
        depth_val = 255 - (i * (255 // num_steps))
        depth[y_start:y_end, :] = depth_val

    return visual, depth

if __name__ == "__main__":
    output_dir = "test_assets"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    visual_img, depth_img = create_perfect_stairs_match()
    
    cv2.imwrite(os.path.join(output_dir, "perfect_stairs_visual.jpg"), visual_img)
    cv2.imwrite(os.path.join(output_dir, "perfect_stairs_depth.jpg"), depth_img)
    
    print(f"Created matched assets in {output_dir}")
