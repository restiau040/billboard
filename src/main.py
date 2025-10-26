#!/usr/bin/env python3
"""
Billboard - Digital Photo Display from Sharepoint

A program that loads pictures from a Sharepoint folder and displays them
on screen, rotating every 10 seconds.

Usage:
    python main.py --folder-id YOUR_ONEDRIVE_FOLDER_ID
    
Setup:
    1. Create a Microsoft Azure app registration
    2. Take note of the client ID, tenant ID, and client secret
    3. Update the .env file with your credentials
    4. Get your OneDrive folder ID from the URL
    5. Run the program with the folder ID
    6. Enjoy your digital photo display!
"""

import sys
import os
import config as c
from sharepoint_client import SharepointClient
from image_display import ImageDisplay
import dotenv


def main():
    shp = SharepointClient()
    disp = ImageDisplay()
    doc_library = os.getenv("DOC_LIBRARY")
    if not doc_library:
        raise ValueError("DOC_LIBRARY environment variable is not set")
    library = shp.get_document_library_by_name(doc_library)
    files = shp.get_images_from_library(drive_id=library["id"], folder_id="root")
    disp.run_slideshow(image_data_list=files, duration=c.DISPLAY_DURATION)

def check_environment_variables():
    """Check if required environment variables are set"""
    required_vars = ["TENANT_ID", "CLIENT_ID", "CLIENT_SECRET", "SHAREPOINT_SITE_URL", "DOC_LIBRARY"]
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print("❌ Missing environment variables:")
        for var in missing_vars:
            print(f"   - {var}")
        print("\nPlease set these environment variables before running this script.")
        print("You can set them in your terminal or create a .env file.")
        return False
    else:
        print("✅ All required environment variables are set.")
        return True

def delete_previous_images():
    """Delete previously downloaded images in the input folder"""
    if not os.path.exists(c.IN_FOLDER):
        return
    for filename in os.listdir(c.IN_FOLDER):
        file_path = os.path.join(c.IN_FOLDER, filename)
        try:
            if os.path.isfile(file_path):
                os.unlink(file_path)
        except Exception as e:
            print(f"❌ Error deleting file {file_path}: {e}")

if __name__ == "__main__":
    dotenv.load_dotenv()
    if not check_environment_variables():
        sys.exit(1)
    delete_previous_images()
    sys.exit(main())
