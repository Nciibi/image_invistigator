import customtkinter as ctk
import tkinter.filedialog as fd
from PIL import Image, ImageTk
import os
import threading
import webbrowser

from core.location_analyzer import LocationAnalyzer
from core.image_search import ImageSearcher

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class MainWindow(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("CyberSec Image OSINT Tool - GPT-4o geolocator")
        self.geometry("1000x750")
        
        self.location_analyzer = LocationAnalyzer()
        self.image_searcher = ImageSearcher()
        self.current_image_path = None

        self._build_gui()

    def _build_gui(self):
        # Top Frame for controls
        self.top_frame = ctk.CTkFrame(self)
        self.top_frame.pack(pady=10, padx=20, fill="x")

        # Upload Area
        self.upload_btn = ctk.CTkButton(self.top_frame, text="Upload Image", command=self.upload_image)
        self.upload_btn.pack(side="left", padx=10, pady=10)

        self.path_label = ctk.CTkLabel(self.top_frame, text="No image selected")
        self.path_label.pack(side="left", padx=10, pady=10)

        # API Key Input
        self.api_key_var = ctk.StringVar()
        self.api_key_entry = ctk.CTkEntry(
            self.top_frame, 
            textvariable=self.api_key_var, 
            placeholder_text="Enter OpenAI API Key...", 
            width=250, 
            show="*"
        )
        self.api_key_entry.pack(side="right", padx=10, pady=10)
        
        self.api_label = ctk.CTkLabel(self.top_frame, text="OpenAI Key:")
        self.api_label.pack(side="right", padx=5)

        # Main content area
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.pack(pady=10, padx=20, fill="both", expand=True)

        # Left panel for Image preview
        self.left_panel = ctk.CTkFrame(self.main_frame, width=400)
        self.left_panel.pack(side="left", fill="both", expand=True, padx=(0, 10))

        self.image_label = ctk.CTkLabel(self.left_panel, text="Image Preview Area")
        self.image_label.pack(pady=20, padx=20, expand=True)

        # Right panel for Results
        self.right_panel = ctk.CTkFrame(self.main_frame, width=450)
        self.right_panel.pack(side="right", fill="both", expand=True)

        # Notebook/Tabs for different analysis
        self.tabview = ctk.CTkTabview(self.right_panel)
        self.tabview.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.tab_exif = self.tabview.add("EXIF & GPS")
        self.tab_ai = self.tabview.add("GPT-4o Geolocation")
        self.tab_search = self.tabview.add("Reverse Search")

        # EXIF Tab Content
        self.exif_textbox = ctk.CTkTextbox(self.tab_exif, wrap="word")
        self.exif_textbox.pack(fill="both", expand=True, padx=10, pady=10)
        self.exif_textbox.insert("0.0", "Upload an image to see EXIF data...")

        # AI Tab Content
        self.ai_btn = ctk.CTkButton(self.tab_ai, text="Run Geolocation Check", command=self.run_ai_analysis)
        self.ai_btn.pack(pady=10)
        
        self.ai_textbox = ctk.CTkTextbox(self.tab_ai, wrap="word")
        self.ai_textbox.pack(fill="both", expand=True, padx=10, pady=10)
        self.ai_textbox.insert("0.0", "Enter your OpenAI key above, upload an image, and click Run.")

        # Search Tab Content
        self.search_label = ctk.CTkLabel(self.tab_search, text="Anonymous Search Links generating...", wraplength=400)
        self.search_label.pack(pady=20)
        
        # Link buttons container
        self.links_frame = ctk.CTkFrame(self.tab_search, fg_color="transparent")
        self.links_frame.pack(fill="x", padx=20, pady=10)

    def upload_image(self):
        filepath = fd.askopenfilename(
            title="Select an Image",
            filetypes=[("Image files", "*.jpg *.jpeg *.png")]
        )
        if filepath:
            self.current_image_path = filepath
            self.path_label.configure(text=os.path.basename(filepath))
            self.display_image(filepath)
            
            # Start fast analysis in background (EXIF)
            threading.Thread(target=self.analyze_exif, args=(filepath,), daemon=True).start()
            self.generate_search_links()

    def display_image(self, filepath):
        try:
            img = Image.open(filepath)
            img.thumbnail((450, 450))  # Resize for preview
            ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(img.width, img.height))
            self.image_label.configure(image=ctk_img, text="")
            self.image_label.image = ctk_img
        except Exception as e:
            self.image_label.configure(text=f"Error loading image: {e}")

    def analyze_exif(self, filepath):
        self.exif_textbox.delete("0.0", "end")
        self.exif_textbox.insert("end", "Extracting EXIF data...\n\n")
        
        exif = self.location_analyzer.extract_exif_data(filepath)
        
        if exif['gps']:
            self.exif_textbox.insert("end", f"[!] GPS Coordinates found: {exif['gps']}\n")
            self.exif_textbox.insert("end", f"Google Maps: https://www.google.com/maps?q={exif['gps'][0]},{exif['gps'][1]}\n\n")
        else:
            self.exif_textbox.insert("end", "[-] No GPS data found in EXIF.\n\n")
            
        self.exif_textbox.insert("end", f"Date/Time: {exif.get('datetime', 'N/A')}\n")
        self.exif_textbox.insert("end", f"Camera: {exif.get('camera', 'N/A')}\n\n")
        self.exif_textbox.insert("end", f"Raw Data:\n{exif.get('raw', {})}")

    def run_ai_analysis(self):
        if not self.current_image_path:
            self.ai_textbox.delete("0.0", "end")
            self.ai_textbox.insert("end", "Please upload an image first.")
            return

        api_key = self.api_key_var.get().strip()
        if not api_key:
            self.ai_textbox.delete("0.0", "end")
            self.ai_textbox.insert("end", "Error: OpenAI API Key is missing. Please enter it in the top right.")
            return

        self.location_analyzer.set_api_key(api_key)
        
        self.ai_textbox.delete("0.0", "end")
        self.ai_textbox.insert("end", "Contacting GPT-4o Vision API... (This may take 10-30 seconds depending on image complexity)\n\n")
        
        # Run API call in a separate thread so GUI doesn't freeze
        threading.Thread(target=self._ai_worker, args=(self.current_image_path,), daemon=True).start()

    def _ai_worker(self, filepath):
        result = self.location_analyzer.analyze_image_openai(filepath)
        # Update GUI from thread
        self.after(0, self._update_ai_textbox, result)

    def _update_ai_textbox(self, text):
        self.ai_textbox.delete("0.0", "end")
        self.ai_textbox.insert("end", text)

    def generate_search_links(self):
        # Clear existing buttons
        for widget in self.links_frame.winfo_children():
            widget.destroy()

        self.search_label.configure(
            text="Image selected. To remain anonymous and avoid scraping blocks, click the links below "
                 "to open the official reverse search engines in your secure browser. Drag & drop the image "
                 f"({os.path.basename(self.current_image_path)}) into the search box."
                 "\n\nPro-Tip: Use a VPN/Tor before clicking."
        )

        links = self.image_searcher.get_search_links()
        for name, url in links.items():
            btn = ctk.CTkButton(
                self.links_frame, 
                text=f"Open {name}", 
                command=lambda u=url, n=name: self._handle_link_click(u, n),
                fg_color="#1f538d",
                hover_color="#14375e"
            )
            btn.pack(pady=5, fill="x")
        
        # Switch to the search tab automatically
        self.tabview.set("Reverse Search")

    def _handle_link_click(self, url, name):
        """Provides feedback and opens the link."""
        self.search_label.configure(text=f"Opening {name} in your browser...")
        success = webbrowser.open(url)
        if not success:
             self.search_label.configure(text=f"Error: Could not open browser for {name}. Please open {url} manually.")
        else:
             self.after(2000, lambda: self.search_label.configure(
                 text=f"Opened {name}. Don't forget to drag & drop the image file into the browser!"
             ))


