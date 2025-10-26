# Billboard - Digital Photo Display

A Python application that loads pictures from a Sharepoint document library and displays them on screen, rotating every x seconds. Perfect for creating a digital photo frame or billboard display.

## Features

- Fetches images directly from Sharepoint document library
- Full-screen slideshow with customizable duration
- Supports common image formats (.jpg, jpeg, png, bmp, gif)
- Automatic image scaling to fit screen while maintaining aspect ratio
- Keyboard controls (ESC or Q to quit)
- Windowed or fullscreen mode

## Setup

### 1. Install Dependencies

The project uses `uv` for dependency management. If you don't have `uv` installed, see:

[uv installation](https://docs.astral.sh/uv/getting-started/installation/)

### 2. Set up an Azure App Registration

- An M365 subscription is required (free for non-profits), register here: [M365](https://m365.cloud.microsoft/)
- Create an Azure App Registration with the name `billboard` in the [Azure Portal](https://portal.azure.com/#view/Microsoft_AAD_RegisteredApps/ApplicationsListBlade)
- Scope: "Accounts in this organizational directory only..."
- Choose `Mobile and desktop applications` and use this redirect URI: [http://localhost:8080/callback](http://localhost:8080/callback)
- When registered, go to the `Certificates & secrets` page and add a client secret with the desired lifetime. Copy the generated secret value to a safe place - you'll need it later
- Next, under `API permissions`, configure permissions for the App Registration:

   - Application permission: MS Graph Sites.Read.All
   - Delegated permission: MS Graph User.Read

- You need to note down the following values of the App Registration:

   - Application (client) ID
   - Directory (tenant) ID
   - the client secret

### 3. Set up a Sharepoint site and library

- go to [your Sharepoint environment](https://your-org-name.sharepoint.com/)
- create a new Communication site from the blank template and name it `billboard`
- in this new site create a document library name `billboard_library`

The value for `SHAREPOINT_SITE_URL` you'll need later on will than be:
`SHAREPOINT_SITE_URL=your-org-name.sharepoint.com:/sites/billboard`

### 4. Setup launch on boot (Raspberry Pi)

Create this new file:

```bash
nano /home/your-username/.config/autostart/billboard.desktop
```

Paste this content into the file (correct paths of not correct):

```billboard.desktop
[Desktop Entry]
Type=Application
Name=Billboard
Exec=/home/your-username/code/billboard/.venv/bin/python /home/your-username/code/billboard/src/main.py
```

## Usage

### Basic Usage

Assuming you're running Linux and place the code into `~/code/billboard`.

```bash
cd ~/code/billboard
source .venv/bin/activate
python src/main.py
```

## Configuration

You can modify settings in `./src/config.py`:

- `DISPLAY_DURATION`: Default seconds per image
- `SCREEN_WIDTH`/`SCREEN_HEIGHT`: Window size when not fullscreen
- `FULLSCREEN`: Whether to start in fullscreen mode
- `SUPPORTED_FORMATS`: List of supported image file extensions
- `IN_FOLDER`, `LOG_FOLDER`, `LOG_FILE`: *absolute* path to the respective folders

Example:

```config.py
# Local server settings
IN_FOLDER = '/home/your-username/code/billboard/in'
LOG_FOLDER = '/home/your-username/code/billboard/logs'
LOG_FILE = '/home/your-username/code/billboard/billboard.log'
```

- In the project root folder (like `/home/your-username/code/billboard/`) create an `.env` file to hold your secret values.
- Paste the values you noted earlier on in this file

Example:
```.env
TENANT_ID=your-tenant-id
CLIENT_ID=your-client-id
CLIENT_SECRET=your-client-secret
SHAREPOINT_SITE_URL=your-organisation-name.sharepoint.com:/sites/billboard
DOC_LIBRARY=billboard_library
```

## Troubleshooting

### "No images found"
- Check that there are images in your Sharepoint document library and that they are downloaded into the `in` folder
- Make sure the folder contains image files with extensions that are in the list `['.jpg', '.jpeg', '.png', '.bmp', '.gif']`

### "Import errors"
Make sure all dependencies are installed:
```bash
uv sync
```

## System Requirements

- Python 3.11+
- Linux/Windows/macOS
- Display server (X11/Wayland on Linux)
- Internet connection for Sharepoint access

## License

This project is open source. Feel free to modify and distribute.