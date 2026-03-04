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
        self.upload_btn = ctk.CTkButton(self.top_frame, text="Upload Image", width=120, command=self.upload_image)
        self.upload_btn.pack(side="left", padx=5, pady=10)

        self.url_var = ctk.StringVar()
        self.url_entry = ctk.CTkEntry(self.top_frame, textvariable=self.url_var, placeholder_text="Or paste image URL...", width=200)
        self.url_entry.pack(side="left", padx=5, pady=10)
        
        self.download_btn = ctk.CTkButton(self.top_frame, text="Download", width=80, command=self.download_from_url)
        self.download_btn.pack(side="left", padx=5, pady=10)

        self.path_label = ctk.CTkLabel(self.top_frame, text="No image selected", text_color="gray")
        self.path_label.pack(side="left", padx=10, pady=10)

        # API Key Input
        self.api_key_var = ctk.StringVar()
        self.api_key_entry = ctk.CTkEntry(
            self.top_frame, 
            textvariable=self.api_key_var, 
            placeholder_text="Enter OpenAI API Key...", 
            width=200, 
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
        self.exif_controls = ctk.CTkFrame(self.tab_exif, fg_color="transparent")
        self.exif_controls.pack(fill="x", padx=10, pady=5)
        
        self.modify_btn = ctk.CTkButton(self.exif_controls, text="Modify EXIF", state="disabled", command=self.open_modify_dialog)
        self.modify_btn.pack(side="left", padx=5)
        
        self.create_btn = ctk.CTkButton(self.exif_controls, text="Create Custom EXIF", state="disabled", command=self.open_create_dialog)
        self.create_btn.pack(side="left", padx=5)

        self.exif_textbox = ctk.CTkTextbox(self.tab_exif, wrap="word", font=("Courier", 12))
        self.exif_textbox.pack(fill="both", expand=True, padx=10, pady=10)
        self.exif_textbox.insert("0.0", "Upload or Download an image to see EXIF data...")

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

    def download_from_url(self):
        url = self.url_var.get().strip()
        if not url:
            self._update_exif_textbox("Error: Please enter a valid image URL.")
            return

        self._update_exif_textbox(f"Downloading image from: {url}...\n")
        threading.Thread(target=self._download_worker, args=(url,), daemon=True).start()

    def _download_worker(self, url):
        filepath = self.location_analyzer.download_image(url)
        if filepath:
            self.after(0, self._on_download_success, filepath)
        else:
            self.after(0, lambda: self._update_exif_textbox("\nFAILED to download image. Check the URL."))

    def _on_download_success(self, filepath):
        self.current_image_path = filepath
        self.path_label.configure(text=os.path.basename(filepath))
        self.display_image(filepath)
        self.analyze_exif(filepath)
        self.generate_search_links()

    def analyze_exif(self, filepath):
        self.exif_textbox.delete("0.0", "end")
        self.exif_textbox.insert("end", "Extracting Advanced Metadata...\n")
        
        # Get the rich-formatted report from the mini-project via LocationAnalyzer
        report = self.location_analyzer.get_advanced_report(filepath)
        
        self.after(0, self._update_exif_textbox, report)
        
        # Also store the raw exif for the modify dialog
        exif_raw = self.location_analyzer.extract_exif_data(filepath)
        self.current_exif = exif_raw
        
        # Update buttons
        if exif_raw.get('raw'):
            self.modify_btn.configure(state="normal")
            self.create_btn.configure(state="disabled")
        else:
            self.modify_btn.configure(state="disabled")
            self.create_btn.configure(state="normal")

    def _update_exif_textbox(self, text):
        self.exif_textbox.delete("0.0", "end")
        self.exif_textbox.insert("end", text)

    def generate_search_links(self):
        # Clear existing buttons
        for widget in self.links_frame.winfo_children():
            widget.destroy()

        self.search_label.configure(
            text=f"Selected: {os.path.basename(self.current_image_path)}\n"
                 "Select a search engine below to perform a manual reverse image search.\n"
                 "Pro-Tip: Use a VPN/Tor for maximum anonymity."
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
        
        self.tabview.set("Reverse Search")

    def _handle_link_click(self, url, name):
        """Provides feedback and opens the link."""
        self.search_label.configure(text=f"Opening {name} in your browser...")
        success = webbrowser.open(url)
        if not success:
             self.search_label.configure(text=f"Error: Could not open browser for {name}.")
        else:
             self.after(2000, lambda: self.search_label.configure(
                 text=f"Opened {name}. Remember to upload/paste your image there!"
             ))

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
        
        threading.Thread(target=self._ai_worker, args=(self.current_image_path,), daemon=True).start()

    def _ai_worker(self, filepath):
        result = self.location_analyzer.analyze_image_openai(filepath)
        self.after(0, self._update_ai_textbox, result)

    def _update_ai_textbox(self, text):
        self.ai_textbox.delete("0.0", "end")
        self.ai_textbox.insert("end", text)

    def open_modify_dialog(self):
        if not self.current_image_path or not self.current_exif: return
        dialog = MetadataDialog(self, "Modify EXIF Data", self.current_exif['raw'], self.save_modified_exif)

    def open_create_dialog(self):
        if not self.current_image_path: return
        dialog = MetadataDialog(self, "Create Custom EXIF", {}, self.save_modified_exif)

    def save_modified_exif(self, new_metadata):
        output = self.location_analyzer.save_metadata(self.current_image_path, new_metadata)
        if output:
            self.exif_textbox.insert("end", f"\n\n[SUCCESS] Saved modified image to:\n{output}")
            self.path_label.configure(text=os.path.basename(output))
            self.current_image_path = output
            self.analyze_exif(output)
        else:
            self.exif_textbox.insert("end", f"\n\n[ERROR] Failed to save metadata.")

class MetadataDialog(ctk.CTkToplevel):
    def __init__(self, parent, title, metadata, callback):
        super().__init__(parent)
        self.title(title)
        self.geometry("500x600")
        self.callback = callback
        self.metadata = metadata.copy()
        self.entries = {}

        self.label = ctk.CTkLabel(self, text=title, font=("Arial", 20, "bold"))
        self.label.pack(pady=10)

        self.scroll_frame = ctk.CTkScrollableFrame(self, width=450, height=400)
        self.scroll_frame.pack(pady=10, padx=20, fill="both", expand=True)

        # Common tags for creation
        common_tags = ["ImageDescription", "Make", "Model", "Software", "DateTime", "Artist", "Copyright"]
        tags_to_show = list(metadata.keys()) if metadata else common_tags

        for tag in tags_to_show:
            row = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
            row.pack(fill="x", pady=2)
            lbl = ctk.CTkLabel(row, text=tag, width=150, anchor="w")
            lbl.pack(side="left")
            ent = ctk.CTkEntry(row, width=250)
            ent.insert(0, str(metadata.get(tag, "")))
            ent.pack(side="left")
            self.entries[tag] = ent

        self.add_tag_btn = ctk.CTkButton(self, text="Add Custom Tag", command=self.add_custom_tag)
        self.add_tag_btn.pack(pady=5)

        self.save_btn = ctk.CTkButton(self, text="Save Changes", fg_color="green", hover_color="darkgreen", command=self.save)
        self.save_btn.pack(pady=10)

    def add_custom_tag(self):
        tag_name = ctk.CTkInputDialog(text="Enter custom tag name (e.g. MySpecialTag):", title="New Tag").get_input()
        if tag_name:
            row = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
            row.pack(fill="x", pady=2)
            lbl = ctk.CTkLabel(row, text=tag_name, width=150, anchor="w")
            lbl.pack(side="left")
            ent = ctk.CTkEntry(row, width=250)
            ent.pack(side="left")
            self.entries[tag_name] = ent

    def save(self):
        new_data = {tag: ent.get() for tag, ent in self.entries.items() if ent.get()}
        self.callback(new_data)
        self.destroy()


