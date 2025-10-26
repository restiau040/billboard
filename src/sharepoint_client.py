from msal import ConfidentialClientApplication
import requests
import os
from typing import List
import config as c

class SharepointClient:
    def __init__(self):
        self.client_id = os.getenv("CLIENT_ID")
        self.client_secret = os.getenv("CLIENT_SECRET")
        self.tenant_id = os.getenv("TENANT_ID")
        self.sharepoint_url = os.getenv("SHAREPOINT_SITE_URL")
        self.authority = f"https://login.microsoftonline.com/{self.tenant_id}"
        self.scope = ["https://graph.microsoft.com/.default"]
        self.token = self._get_access_token()
        self.site_id = self._get_site_id()

    def _get_access_token(self) -> str:
        app = ConfidentialClientApplication(
            self.client_id,
            authority=self.authority,
            client_credential=self.client_secret,
        )
        result = app.acquire_token_for_client(scopes=self.scope)
        if result and "access_token" in result:
            return result["access_token"]
        else:
            error_msg = result.get("error_description", "Unknown error") if result else "No result returned"
            raise Exception(f"Could not obtain access token: {error_msg}")

    def _get_site_id(self) -> str:
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/json",
        }
        
        if not self.sharepoint_url:
            raise ValueError("SharePoint URL is not configured")
            
        # Parse the SharePoint URL to extract hostname and site path
        # Expected format: https://tenant.sharepoint.com/sites/sitename/...
        if self.sharepoint_url.startswith("https://"):
            url_parts = self.sharepoint_url.replace("https://", "").split("/")
            hostname = url_parts[0]
            site_path = "/".join(url_parts[1:3])
            
            # Use the correct Graph API format for getting site by hostname and path
            url = f"https://graph.microsoft.com/v1.0/sites/{hostname}:/{site_path}"
        else:
            # Fallback to original behavior if URL format is unexpected
            url = f"https://graph.microsoft.com/v1.0/sites/{self.sharepoint_url}"
            
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        site_info = response.json()
        site_id = site_info.get("id")
        if not site_id:
            raise ValueError("Could not retrieve site ID from SharePoint")
        return site_id

    def get_document_libraries(self) -> List[dict]:
        """Get all document libraries for the site"""
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/json",
        }
        url = f"https://graph.microsoft.com/v1.0/sites/{self.site_id}/drives"
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        return response.json().get("value", [])

    def get_document_library_by_name(self, library_name: str) -> dict:
        """Get a specific document library by name"""
        libraries = self.get_document_libraries()
        for library in libraries:
            if library.get("name", "").lower() == library_name.lower():
                return library
        raise ValueError(f"Document library '{library_name}' not found")

    def get_images_from_library(self, folder_id: str, drive_id: str | None = None) -> List[dict]:
        """Get images from a SharePoint document library"""
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/json",
        }
        
        if drive_id:
            # Use specific drive
            url = f"https://graph.microsoft.com/v1.0/sites/{self.site_id}/drives/{drive_id}/items/{folder_id}/children"
        else:
            # Use default drive for the site
            url = f"https://graph.microsoft.com/v1.0/sites/{self.site_id}/drive/items/{folder_id}/children"
            
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        items = response.json().get("value", [])
        if len(items) == 0:
            raise ValueError(f"No items found in folder ID '{folder_id}'")

        image_files = [
            item for item in items 
            if item.get("file") and item["file"]["mimeType"].startswith("image/")
        ]
        if not image_files:
            raise ValueError(f"No image files found in folder ID '{folder_id}'")
        self._store_image_locally(image_files)
        return image_files

    def _store_image_locally(self, image_files: List[dict]) -> None:
        """Store the image content locally and return the file path"""
        local_paths = []
        for file in image_files:
            local_path = os.path.join(c.IN_FOLDER, file["name"])
            os.makedirs(os.path.dirname(local_path), exist_ok=True)
            with open(local_path, "wb") as f:
                content = self._download_image(file["id"], file['@microsoft.graph.downloadUrl'])
                f.write(content)


    def _download_image(self, file_id: str, download_url: str | None = None) -> bytes:
        """Download image content by file ID"""
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/json",
        }
        if not download_url:
            url = f"https://graph.microsoft.com/v1.0/sites/{self.site_id}/drive/items/{file_id}/content"
            response = requests.get(url, headers=headers)
        else:
            response = requests.get(download_url, headers=headers)
        response.raise_for_status()
        return response.content
