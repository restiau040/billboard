import pygame
import io
import time
from PIL import Image
from typing import List, Optional, Tuple
import config as c


class ImageDisplay:
    def __init__(self):
        pygame.init()
        
        # Set up display
        if c.FULLSCREEN:
            self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
            self.screen_width, self.screen_height = self.screen.get_size()
        else:
            self.screen = pygame.display.set_mode((c.SCREEN_WIDTH, c.SCREEN_HEIGHT))
            self.screen_width, self.screen_height = c.SCREEN_WIDTH, c.SCREEN_HEIGHT
        
        pygame.display.set_caption("Billboard - Digital Photo Display")
        
        self.clock = pygame.time.Clock()
        self.running = True
        
        print(f"Display initialized: {self.screen_width}x{self.screen_height}")
    
    def load_image_from_bytes(self, image_data: bytes, max_size: Optional[Tuple[int, int]] = None) -> Optional[pygame.Surface]:
        """Load and resize image from bytes data"""
        try:
            # Use PIL to load and resize the image
            pil_image = Image.open(io.BytesIO(image_data))
            
            # Convert to RGB if necessary
            if pil_image.mode != 'RGB':
                pil_image = pil_image.convert('RGB')
            
            # Calculate size to fit screen while maintaining aspect ratio
            if max_size is None:
                max_size = (self.screen_width, self.screen_height)
            
            # Calculate the scaling factor
            img_width, img_height = pil_image.size
            scale_x = max_size[0] / img_width
            scale_y = max_size[1] / img_height
            scale = min(scale_x, scale_y)
            
            new_width = int(img_width * scale)
            new_height = int(img_height * scale)
            
            # Resize the image
            pil_image = pil_image.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            # Convert PIL image to pygame surface
            image_string = pil_image.tobytes()
            pygame_surface = pygame.image.fromstring(image_string, (new_width, new_height), 'RGB')
            
            return pygame_surface
            
        except Exception as e:
            print(f"Error loading image: {e}")
            return None
    
    def display_image(self, surface: pygame.Surface) -> None:
        """Display an image surface on the screen, centered"""
        # Fill screen with black
        self.screen.fill((0, 0, 0))
        
        # Center the image
        surface_rect = surface.get_rect()
        surface_rect.center = (self.screen_width // 2, self.screen_height // 2)
        
        # Draw the image
        self.screen.blit(surface, surface_rect)
        pygame.display.flip()
    
    def display_text(self, text: str, font_size: int = 48, color: Tuple[int, int, int] = (255, 255, 255)) -> None:
        """Display text message on screen"""
        self.screen.fill((0, 0, 0))
        
        font = pygame.font.Font(None, font_size)
        text_lines = text.split('\n')
        
        total_height = len(text_lines) * font_size
        start_y = (self.screen_height - total_height) // 2
        
        for i, line in enumerate(text_lines):
            text_surface = font.render(line, True, color)
            text_rect = text_surface.get_rect()
            text_rect.center = (self.screen_width // 2, start_y + i * font_size)
            self.screen.blit(text_surface, text_rect)
        
        pygame.display.flip()
    
    def check_events(self) -> bool:
        """Check for pygame events, return False if should quit"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE or event.key == pygame.K_q:
                    return False
        return True
    
    def close(self) -> None:
        """Close the display"""
        pygame.quit()
    
    def run_slideshow(self, image_data_list: List[dict], duration: int) -> None:
        """Run a slideshow with the provided images"""
        if not image_data_list:
            self.display_text("No images found!\nPress ESC or Q to quit")
            
            # Wait for quit event
            while self.check_events():
                self.clock.tick(60)
            return
        
        if duration is None:
            duration = c.DISPLAY_DURATION
        
        current_image_index = 0
        last_change_time = time.time()
        current_surface = None
        
        print(f"Starting slideshow with {len(image_data_list)} images")
        print("Press ESC or Q to quit")
        
        while self.check_events():
            current_time = time.time()
            
            # Check if it's time to change image
            if current_time - last_change_time >= duration or current_surface is None:
                # Load and display next image
                image_name = image_data_list[current_image_index]['name']
                image_path = f"{c.IN_FOLDER}/{image_name}"
                with open(image_path, 'rb') as f:
                    image_bytes = f.read()
                print(f"Displaying: {image_name}")

                surface = self.load_image_from_bytes(image_bytes)
                if surface:
                    current_surface = surface
                    self.display_image(current_surface)
                else:
                    self.display_text(f"Failed to load: {image_name}")
                
                # Move to next image
                current_image_index = (current_image_index + 1) % len(image_data_list)
                last_change_time = current_time
            
            self.clock.tick(60)  # Limit to 60 FPS
