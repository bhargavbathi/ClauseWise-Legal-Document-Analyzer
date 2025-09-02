"""
Setup script for ClauseWise installation and model downloads.
"""
import subprocess
import sys
import os

def install_requirements():
    """Install required packages."""
    print("Installing Python packages...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])

def download_spacy_model():
    """Download spaCy English model."""
    print("Downloading spaCy English model...")
    try:
        subprocess.check_call([sys.executable, "-m", "spacy", "download", "en_core_web_sm"])
        print("spaCy model downloaded successfully")
    except subprocess.CalledProcessError:
        print("Failed to download spaCy model. Please run manually: python -m spacy download en_core_web_sm")

def setup_environment():
    """Set up environment file."""
    if not os.path.exists('.env'):
        print("Creating .env file from template...")
        with open('.env.example', 'r') as template:
            content = template.read()
        with open('.env', 'w') as env_file:
            env_file.write(content)
        print(".env file created. Please add your API keys.")
    else:
        print(".env file already exists")

def main():
    """Main setup function."""
    print("Setting up ClauseWise...")
    
    try:
        install_requirements()
        download_spacy_model()
        setup_environment()
        
        print("\nSetup completed successfully!")
        print("\nNext steps:")
        print("1. Add your IBM Watson API credentials to the .env file")
        print("2. Run the application: streamlit run app.py")
        
    except Exception as e:
        print(f"Setup failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
