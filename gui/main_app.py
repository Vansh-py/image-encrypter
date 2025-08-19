import tkinter as tk
from tkinter import ttk, messagebox
from stegano import crypto, stego, utils
import os
from pathlib import Path

class SteganoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Secure Steganography")
        self.root.geometry("600x500")
        
        # Configure paths
        self.IMAGE_DIR = "images"
        self.CODED_DIR = "coded_images"
        self.DECRYPT_DIR = "decrypt"
        
        # Create directories if missing
        for d in [self.IMAGE_DIR, self.CODED_DIR, self.DECRYPT_DIR]:
            os.makedirs(d, exist_ok=True)
        
        self.image_paths = {}  # mapping from display string to full path (for encode)
        self.decrypt_paths = {} # mapping from display string to full path (for decode)
        
        self.create_widgets()
        self.refresh_images()
        self.refresh_decrypt_images()
    
    def create_widgets(self):
        # Notebook for tabs
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Encoder Tab
        encoder_frame = ttk.Frame(notebook)
        notebook.add(encoder_frame, text="Encode")
        self.build_encoder(encoder_frame)
        
        # Decoder Tab
        decoder_frame = ttk.Frame(notebook)
        notebook.add(decoder_frame, text="Decode")
        self.build_decoder(decoder_frame)
    
    def build_encoder(self, parent):
        # Image selection
        ttk.Label(parent, text="Source Image:").grid(row=0, column=0, padx=5, pady=5)
        self.img_combobox = ttk.Combobox(parent, state="readonly", width=50)
        self.img_combobox.grid(row=0, column=1, padx=5, pady=5)
        ttk.Button(parent, text="Refresh", command=self.refresh_images).grid(row=0, column=2, padx=5, pady=5)
        
        # Message input
        ttk.Label(parent, text="Secret Message:").grid(row=1, column=0, padx=5, pady=5)
        self.message_entry = tk.Text(parent, height=5, width=50)
        self.message_entry.grid(row=1, column=1, padx=5, pady=5)
        
        # Password
        ttk.Label(parent, text="Password:").grid(row=2, column=0, padx=5, pady=5)
        self.password_entry = ttk.Entry(parent, show="*", width=50)
        self.password_entry.grid(row=2, column=1, padx=5, pady=5)
        
        # Encode button
        ttk.Button(parent, text="Encode Message", command=self.encode).grid(row=3, column=1, pady=10)
    
    def build_decoder(self, parent):
        # Image selection for decoding
        ttk.Label(parent, text="Encoded Image:").grid(row=0, column=0, padx=5, pady=5)
        self.decrypt_combobox = ttk.Combobox(parent, state="readonly", width=50)
        self.decrypt_combobox.grid(row=0, column=1, padx=5, pady=5)
        ttk.Button(parent, text="Refresh", command=self.refresh_decrypt_images).grid(row=0, column=2, padx=5, pady=5)
        
        # Password
        ttk.Label(parent, text="Password:").grid(row=1, column=0, padx=5, pady=5)
        self.decrypt_pass_entry = ttk.Entry(parent, show="*", width=50)
        self.decrypt_pass_entry.grid(row=1, column=1, padx=5, pady=5)
        
        # Decode button
        ttk.Button(parent, text="Decode Message", command=self.decode).grid(row=2, column=1, pady=10)
        
        # Message display
        ttk.Label(parent, text="Decrypted Message:").grid(row=3, column=0, padx=5, pady=5, sticky='nw')
        self.result_text = tk.Text(parent, height=5, width=50, state="disabled")
        self.result_text.grid(row=3, column=1, padx=5, pady=5)
    
    def refresh_images(self):
        """Load images from directory and update combobox"""
        images = utils.get_image_files(self.IMAGE_DIR)
        display_values = [f"{name} ({Path(full_path).suffix[1:]})" for full_path, name in images]
        self.img_combobox['values'] = display_values
        self.image_paths = {display: full_path for display, (full_path, name) in zip(display_values, images)}
        if display_values:
            self.img_combobox.current(0)
    
    def refresh_decrypt_images(self):
        """Load images from decrypt directory and update combobox"""
        images = utils.get_image_files(self.DECRYPT_DIR)
        display_values = [f"{name} ({Path(full_path).suffix[1:]})" for full_path, name in images]
        self.decrypt_combobox['values'] = display_values
        self.decrypt_paths = {display: full_path for display, (full_path, name) in zip(display_values, images)}
        if display_values:
            self.decrypt_combobox.current(0)
    
    def encode(self):
        # Get selected image
        selection = self.img_combobox.get()
        if not selection or selection not in self.image_paths:
            messagebox.showerror("Error", "Select a valid image first!")
            return
        
        # Get full path to image
        input_path = self.image_paths[selection]
        output_path = utils.prepare_output_path(input_path, self.CODED_DIR)
        
        # Process message
        message = self.message_entry.get("1.0", tk.END).strip()
        password = self.password_entry.get()
        
        if not message:
            messagebox.showerror("Error", "Message cannot be empty!")
            return
        if not password:
            messagebox.showerror("Error", "Password cannot be empty!")
            return
        
        try:
            # Encrypt and convert to bytes
            encrypted = crypto.encrypt_message(message, password)
            # Encode into image
            stego.encode_image(input_path, encrypted, output_path)
            messagebox.showinfo("Success", f"Message encoded in:\n{output_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Encoding failed: {str(e)}")
    
    def decode(self):
        # Get selected image
        selection = self.decrypt_combobox.get()
        if not selection or selection not in self.decrypt_paths:
            messagebox.showerror("Error", "Select a valid image first!")
            return
        
        # Get full path to image
        input_path = self.decrypt_paths[selection]
        password = self.decrypt_pass_entry.get()
        
        if not password:
            messagebox.showerror("Error", "Password cannot be empty!")
            return
        
        try:
            # Extract binary data
            binary_data = stego.decode_image(input_path)
            if not binary_data:
                messagebox.showerror("Error", "No hidden message found!")
                return
            # Decrypt and verify
            message = crypto.decrypt_message(binary_data, password)
            # Display in the result text box
            self.result_text.config(state="normal")
            self.result_text.delete(1.0, tk.END)
            self.result_text.insert(tk.END, message)
            self.result_text.config(state="disabled")
        except Exception as e:
            messagebox.showerror("Error", f"Decoding failed: {str(e)}")