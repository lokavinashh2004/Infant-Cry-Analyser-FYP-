import subprocess
import os
import sys

def run_script(script_name):
    print(f"\n--- Running {script_name} ---")
    try:
        # Run the script and wait for it to complete
        result = subprocess.run([sys.executable, script_name], check=True)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error running {script_name}: {e}")
        return False

def main():
    # Paths to the scripts
    scripts = [
        "preprocess_audio.py",
        "extract_features.py",
        "train_model.py"
    ]
    
    # Core loop
    for script in scripts:
        if not run_script(script):
            print(f"\nPipeline failed at {script}. Aborting.")
            return

    print("\n" + "="*40)
    print("Retraining Pipeline Completed Successfully!")
    print("New model saved to models/final_model.h5")
    print("="*40)

if __name__ == "__main__":
    # Ensure we are in the backend directory
    if os.path.basename(os.getcwd()) != "backend":
        print("Please run this script from the 'backend' directory.")
    else:
        main()
