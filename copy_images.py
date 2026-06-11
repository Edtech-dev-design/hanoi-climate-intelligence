import os
import glob
import shutil

def copy_latest_images():
    brain_dir = r"C:\Users\admin\.gemini\antigravity\brain\6398366f-5935-4287-9a22-2e9743689f8c"
    dest_dir = r"c:\APP AI\static\images"
    os.makedirs(dest_dir, exist_ok=True)
    
    prefixes = ["hanoi_wind_corridor", "hanoi_sponge_city", "hanoi_vertical_forests"]
    
    for prefix in prefixes:
        # Find files matching prefix in brain_dir
        pattern = os.path.join(brain_dir, f"{prefix}*.png")
        matching_files = glob.glob(pattern)
        
        if matching_files:
            # Get the latest modified file
            latest_file = max(matching_files, key=os.path.getmtime)
            dest_file = os.path.join(dest_dir, f"{prefix}.png")
            print(f"Copying {latest_file} -> {dest_file}")
            shutil.copy2(latest_file, dest_file)
        else:
            print(f"No files found matching pattern: {pattern}")

if __name__ == "__main__":
    copy_latest_images()
