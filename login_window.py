import customtkinter as ctk
from tkinter import messagebox
from auth_manager import AuthManager

# Set appearance mode and color theme
ctk.set_appearance_mode("light")  # Modes: "System" (standard), "Dark", "Light"
ctk.set_default_color_theme("blue")  # Themes: "blue" (standard), "green", "dark-blue"

class LoginWindow:
    def __init__(self, root):
        self.root = root
        self.auth = AuthManager()
        self.setup_ui()
    
    def setup_ui(self):
        """Create modern responsive login window UI with customtkinter"""
        self.root.title("Student Performance Dashboard - Login")
        self.root.geometry("900x700")
        self.root.resizable(True, True)  # Enable window resizing
        self.root.minsize(700, 600)  # Set minimum window size
        
        # Ensure window decorations (maximize/minimize buttons) are visible
        self.root.attributes('-topmost', False)  # Ensure window is not always on top
        
        # For Windows - ensure window has standard decorations
        try:
            self.root.state('normal')  # Ensure normal window state
            # Enable maximize button explicitly
            self.root.wm_attributes('-toolwindow', False)
            
            # Additional Windows-specific attributes to ensure window controls
            if self.root.tk.call('tk', 'windowingsystem') == 'win32':
                # Ensure all window decorations are enabled
                self.root.wm_attributes('-disabled', False)
                
        except Exception:
            pass
        
        # Enable window controls after a short delay to ensure proper initialization
        self.root.after(100, self._ensure_window_controls)
        
        # Center window
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
        
        # Main frame with modern styling
        main_frame = ctk.CTkFrame(self.root, corner_radius=0)
        main_frame.pack(fill="both", expand=True)
        
        # Header with gradient-like effect
        header = ctk.CTkFrame(main_frame, height=80, corner_radius=0, fg_color="#2c3e50")
        header.pack(fill="x", pady=(0, 20))
        header.pack_propagate(False)
        
        header_label = ctk.CTkLabel(
            header,
            text="🎓 Student Performance Dashboard",
            font=("Arial", 20, "bold"),
            text_color="white"
        )
        header_label.pack(pady=20)
        
        # Content container with modern card-like appearance
        content = ctk.CTkFrame(main_frame, corner_radius=15, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=40, pady=20)
        
        # Modern tabview instead of notebook - responsive sizing
        self.tab_view = ctk.CTkTabview(content, corner_radius=15)
        self.tab_view.pack(pady=20, padx=20, fill="both", expand=True)
        
        # Add tabs
        self.tab_view.add("Login")
        self.tab_view.add("Register")
        
        # Create tab content
        self.create_login_tab(self.tab_view.tab("Login"))
        self.create_register_tab(self.tab_view.tab("Register"))
        
        # Bind resize event for responsive behavior
        self.root.bind("<Configure>", self._on_window_resize)
        
        # Add keyboard bindings for better UX
        self._setup_keyboard_bindings()
        
        # Set initial responsive layout
        self.root.after(200, self._set_initial_layout)
        
        # Initialize responsive state tracking
        self._current_screen_size = "medium"
        self._animation_in_progress = False
        
        # Bind window state change events
        self.root.bind('<Map>', self._on_window_map)
        self.root.bind('<Unmap>', self._on_window_unmap)
    
    def _set_initial_layout(self):
        """Set initial responsive layout based on current window size"""
        try:
            window_width = self.root.winfo_width()
            window_height = self.root.winfo_height()
            
            # Apply initial responsive layout
            if window_width < 700:
                self._adjust_for_extra_small_screen()
            elif window_width < 900:
                self._adjust_for_small_screen()
            elif window_width < 1200:
                self._adjust_for_medium_screen()
            elif window_width < 1600:
                self._adjust_for_large_screen()
            else:
                self._adjust_for_extra_large_screen()
            
            # Apply vertical spacing adjustments
            self._adjust_vertical_spacing(window_height)
            
            # Apply font size adjustments
            self._adjust_font_sizes(window_width)
            
        except Exception as e:
            print(f"Initial layout error: {e}")
            # Fallback to medium screen layout
            self._adjust_for_medium_screen()
    
    def _on_window_map(self, event):
        """Handle window map events (when window becomes visible)"""
        if event.widget == self.root:
            # Ensure window decorations are properly set
            try:
                self.root.update_idletasks()
            except Exception:
                pass
    
    def _on_window_unmap(self, event):
        """Handle window unmap events (when window becomes hidden)"""
        if event.widget == self.root:
            # Handle window minimization
            pass
    
    def _ensure_window_controls(self):
        """Ensure maximize and minimize buttons are available"""
        try:
            # Force window to have standard decorations
            self.root.wm_resizable(True, True)
            
            # Ensure window is not overriding decorations
            self.root.wm_overrideredirect(False)
            
            # Set window to normal state to ensure controls are visible
            if self.root.state() != 'normal':
                self.root.state('normal')
                
            # Update window to apply changes
            self.root.update_idletasks()
            
        except Exception as e:
            print(f"Warning: Could not ensure window controls: {e}")
    
    def _toggle_fullscreen(self, event=None):
        """Toggle fullscreen mode"""
        try:
            self.is_fullscreen = not self.is_fullscreen
            if self.is_fullscreen:
                self.root.state('zoomed')  # Windows maximize
            else:
                self.root.state('normal')
        except Exception:
            pass
    
    def _minimize_window(self, event=None):
        """Minimize the window"""
        try:
            self.root.state('iconic')
        except Exception:
            pass
    
    def _close_window(self, event=None):
        """Close the window"""
        try:
            self.root.quit()
        except Exception:
            pass
    
    def _on_window_resize(self, event):
        """Handle window resize events for responsive design"""
        if event.widget == self.root:
            # Debounce resize events to prevent excessive updates
            if hasattr(self, '_resize_timer'):
                self.root.after_cancel(self._resize_timer)
            
            self._resize_timer = self.root.after(100, self._handle_resize_delayed)
    
    def _handle_resize_delayed(self):
        """Handle resize with debouncing to improve performance"""
        try:
            # Update widget sizes based on window size
            window_width = self.root.winfo_width()
            window_height = self.root.winfo_height()
            
            if hasattr(self, 'tab_view') and not self._animation_in_progress:
                # Determine new screen size category
                new_screen_size = self._get_screen_size_category(window_width)
                
                # Only update if screen size category changed
                if new_screen_size != self._current_screen_size:
                    self._animation_in_progress = True
                    self._current_screen_size = new_screen_size
                    
                    # Adjust layout based on window size with smooth transitions
                    if new_screen_size == "extra_small":
                        self._adjust_for_extra_small_screen()
                    elif new_screen_size == "small":
                        self._adjust_for_small_screen()
                    elif new_screen_size == "medium":
                        self._adjust_for_medium_screen()
                    elif new_screen_size == "large":
                        self._adjust_for_large_screen()
                    else:  # extra_large
                        self._adjust_for_extra_large_screen()
                    
                    # Update responsive status indicator
                    self._update_responsive_status(new_screen_size)
                    
                    # Reset animation flag after a short delay
                    self.root.after(150, self._reset_animation_flag)
                
                # Adjust padding based on window height
                self._adjust_vertical_spacing(window_height)
                
                # Update font sizes for very large screens
                self._adjust_font_sizes(window_width)
                
        except Exception as e:
            print(f"Resize error: {e}")
    
    def _adjust_for_extra_small_screen(self):
        """Adjust layout for extra small screens (< 700px)"""
        try:
            # Very compact layout for mobile-like screens
            width = 250
            if hasattr(self, 'login_username'):
                self.login_username.configure(width=width, height=35)
                self.login_password.configure(width=width, height=35)
                self.login_btn.configure(width=width, height=40)
            if hasattr(self, 'reg_username'):
                self.reg_username.configure(width=width, height=35)
                self.reg_password.configure(width=width, height=35)
                self.reg_confirm.configure(width=width, height=35)
                self.reg_role.configure(width=width, height=35)
            if hasattr(self, 'register_btn'):
                self.register_btn.configure(width=width, height=40)
            if hasattr(self, 'confirm_btn'):
                self.confirm_btn.configure(width=width, height=40)
        except Exception:
            pass
    
    def _adjust_for_small_screen(self):
        """Adjust layout for small screens (700-900px)"""
        try:
            # Compact layout for smaller screens
            width = 280
            if hasattr(self, 'login_username'):
                self.login_username.configure(width=width, height=38)
                self.login_password.configure(width=width, height=38)
                self.login_btn.configure(width=width, height=42)
            if hasattr(self, 'reg_username'):
                self.reg_username.configure(width=width, height=38)
                self.reg_password.configure(width=width, height=38)
                self.reg_confirm.configure(width=width, height=38)
                self.reg_role.configure(width=width, height=38)
            if hasattr(self, 'register_btn'):
                self.register_btn.configure(width=width, height=42)
            if hasattr(self, 'confirm_btn'):
                self.confirm_btn.configure(width=width, height=42)
        except Exception:
            pass
    
    def _adjust_for_medium_screen(self):
        """Adjust layout for medium screens (900-1200px)"""
        try:
            # Standard layout - default size
            width = 320
            if hasattr(self, 'login_username'):
                self.login_username.configure(width=width, height=40)
                self.login_password.configure(width=width, height=40)
                self.login_btn.configure(width=width, height=45)
            if hasattr(self, 'reg_username'):
                self.reg_username.configure(width=width, height=40)
                self.reg_password.configure(width=width, height=40)
                self.reg_confirm.configure(width=width, height=40)
                self.reg_role.configure(width=width, height=40)
            if hasattr(self, 'register_btn'):
                self.register_btn.configure(width=width, height=45)
            if hasattr(self, 'confirm_btn'):
                self.confirm_btn.configure(width=width, height=45)
        except Exception:
            pass
    
    def _adjust_for_large_screen(self):
        """Adjust layout for large screens (1200-1600px)"""
        try:
            # Larger layout for big screens
            width = 400
            if hasattr(self, 'login_username'):
                self.login_username.configure(width=width, height=45)
                self.login_password.configure(width=width, height=45)
                self.login_btn.configure(width=width, height=50)
            if hasattr(self, 'reg_username'):
                self.reg_username.configure(width=width, height=45)
                self.reg_password.configure(width=width, height=45)
                self.reg_confirm.configure(width=width, height=45)
                self.reg_role.configure(width=width, height=45)
            if hasattr(self, 'register_btn'):
                self.register_btn.configure(width=width, height=50)
            if hasattr(self, 'confirm_btn'):
                self.confirm_btn.configure(width=width, height=50)
        except Exception:
            pass
    
    def _adjust_for_extra_large_screen(self):
        """Adjust layout for extra large screens (> 1600px)"""
        try:
            # Maximum layout for very large screens
            width = 480
            if hasattr(self, 'login_username'):
                self.login_username.configure(width=width, height=50)
                self.login_password.configure(width=width, height=50)
                self.login_btn.configure(width=width, height=55)
            if hasattr(self, 'reg_username'):
                self.reg_username.configure(width=width, height=50)
                self.reg_password.configure(width=width, height=50)
                self.reg_confirm.configure(width=width, height=50)
                self.reg_role.configure(width=width, height=50)
            if hasattr(self, 'register_btn'):
                self.register_btn.configure(width=width, height=55)
            if hasattr(self, 'confirm_btn'):
                self.confirm_btn.configure(width=width, height=55)
        except Exception:
            pass
    
    def _adjust_vertical_spacing(self, window_height):
        """Adjust vertical spacing based on window height"""
        try:
            if window_height < 600:
                # Compact vertical spacing for short windows
                spacing_multiplier = 0.7
            elif window_height > 900:
                # Generous spacing for tall windows
                spacing_multiplier = 1.3
            else:
                # Standard spacing
                spacing_multiplier = 1.0
            
            # Apply spacing adjustments (this would require storing original padding values)
            # For now, we'll adjust the content padding dynamically
            if hasattr(self, 'tab_view'):
                base_pady = 20
                new_pady = int(base_pady * spacing_multiplier)
                # Note: CustomTkinter doesn't allow dynamic padding changes easily
                # This is a placeholder for future enhancement
                
        except Exception:
            pass
    
    def _adjust_font_sizes(self, window_width):
        """Adjust font sizes based on window width for better readability"""
        try:
            if window_width < 700:
                # Smaller fonts for small screens
                header_size = 16
                title_size = 14
                label_size = 10
                button_size = 12
            elif window_width > 1600:
                # Larger fonts for large screens
                header_size = 24
                title_size = 20
                label_size = 14
                button_size = 16
            else:
                # Standard fonts (already set in UI creation)
                return
            
            # Update header font if accessible
            # Note: Font updates would require storing widget references
            # This is a framework for future font scaling implementation
            
        except Exception:
            pass
    
    def _get_responsive_padding(self, window_width):
        """Calculate responsive padding based on window width"""
        if window_width < 700:
            return {"padx": 15, "pady": 10}
        elif window_width > 1400:
            return {"padx": 60, "pady": 30}
        else:
            return {"padx": 40, "pady": 20}
    
    def _get_screen_size_category(self, width):
        """Get screen size category based on width"""
        if width < 700:
            return "extra_small"
        elif width < 900:
            return "small"
        elif width < 1200:
            return "medium"
        elif width < 1600:
            return "large"
        else:
            return "extra_large"
    
    def _reset_animation_flag(self):
        """Reset animation flag to allow new responsive updates"""
        self._animation_in_progress = False
    
    def _update_responsive_status(self, screen_size):
        """Update the responsive status indicator"""
        try:
            if hasattr(self, 'responsive_status'):
                size_names = {
                    "extra_small": "Extra Small (Mobile)",
                    "small": "Small (Tablet)",
                    "medium": "Medium (Desktop)",
                    "large": "Large (Wide Screen)",
                    "extra_large": "Extra Large (Ultra Wide)"
                }
                status_text = f"Responsive: {size_names.get(screen_size, 'Unknown')}"
                self.responsive_status.configure(text=status_text)
        except Exception:
            pass
    
    def _setup_keyboard_bindings(self):
        """Setup keyboard shortcuts for better user experience"""
        # Bind Enter key to login when in login tab
        self.root.bind('<Return>', self._on_enter_pressed)
        # Bind Escape key to clear fields
        self.root.bind('<Escape>', self._on_escape_pressed)
        
        # Add window control shortcuts
        self.root.bind('<F11>', self._toggle_fullscreen)
        self.root.bind('<Alt-F4>', self._close_window)
        self.root.bind('<Control-m>', self._minimize_window)
        
        # Track fullscreen state
        self.is_fullscreen = False
    
    def _on_enter_pressed(self, event):
        """Handle Enter key press"""
        current_tab = self.tab_view.get()
        if current_tab == "Login":
            self.login()
        elif current_tab == "Register":
            self.register()
    
    def _on_escape_pressed(self, event):
        """Handle Escape key press - clear current tab fields"""
        current_tab = self.tab_view.get()
        if current_tab == "Login":
            self.login_username.delete(0, "end")
            self.login_password.delete(0, "end")
            self.login_username.focus()
        elif current_tab == "Register":
            self.reg_username.delete(0, "end")
            self.reg_password.delete(0, "end")
            self.reg_confirm.delete(0, "end")
            self.reg_role.set("")
            self.reg_username.focus()
    
    def create_login_tab(self, parent):
        """Create modern login tab"""
        # Login header
        login_header = ctk.CTkLabel(
            parent,
            text="Student Performance Login",
            font=("Arial", 18, "bold"),
            text_color=("#2c3e50", "#ecf0f1")
        )
        login_header.pack(pady=(15, 10))
        
        # Subtitle
        subtitle_label = ctk.CTkLabel(
            parent,
            text="Login to your account",
            font=("Arial", 14),
            text_color=("#7f8c8d", "#bdc3c7")
        )
        subtitle_label.pack(pady=(0, 25))
        
        # Login form container - centered and responsive
        form_frame = ctk.CTkFrame(parent, corner_radius=10, fg_color="transparent")
        form_frame.pack(pady=10, padx=20, fill="both", expand=True)
        
        # Create a centered container for form elements
        center_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        center_frame.pack(expand=True)
        
        # Username field
        username_label = ctk.CTkLabel(center_frame, text="Username:", font=("Arial", 12))
        username_label.pack(pady=(10, 2), anchor="w")
        
        self.login_username = ctk.CTkEntry(
            center_frame, 
            width=320, 
            height=40,
            font=("Arial", 12),
            placeholder_text="Enter your username",
            corner_radius=8
        )
        self.login_username.pack(pady=(0, 10))
        
        # Password field
        password_label = ctk.CTkLabel(center_frame, text="Password:", font=("Arial", 12))
        password_label.pack(pady=(0, 2), anchor="w")
        
        self.login_password = ctk.CTkEntry(
            center_frame, 
            width=320, 
            height=40,
            font=("Arial", 12),
            placeholder_text="Enter your password",
            show="•",
            corner_radius=8
        )
        self.login_password.pack(pady=(0, 15))
        
        # Set initial focus to username field
        self.root.after(100, lambda: self.login_username.focus())
        
        # Modern login button - positioned right after password
        self.login_btn = ctk.CTkButton(
            center_frame,
            text="Login",
            command=self.login,
            width=320,
            height=45,
            font=("Arial", 14, "bold"),
            corner_radius=8,
            fg_color="#27ae60",
            hover_color="#229954"
        )
        self.login_btn.pack(pady=(5, 20))
        
        # Demo accounts info with modern styling - moved after button
        demo_frame = ctk.CTkFrame(center_frame, corner_radius=8, fg_color=("#ecf0f1", "#34495e"))
        demo_frame.pack(pady=10, fill="x")
        
        demo_label = ctk.CTkLabel(
            demo_frame,
            text="Demo Accounts:\nAdmin: admin / admin123\nTeacher: teacher1 / teacher123\nStudent: student1 / student123",
            font=("Arial", 10),
            text_color=("#34495e", "#ecf0f1"),
            justify="left"
        )
        demo_label.pack(pady=12)
        
        # Window controls info
        controls_frame = ctk.CTkFrame(center_frame, corner_radius=8, fg_color=("#f8f9fa", "#2c3e50"))
        controls_frame.pack(pady=(10, 0), fill="x")
        
        controls_label = ctk.CTkLabel(
            controls_frame,
            text="Window Controls: F11 (Fullscreen) | Ctrl+M (Minimize) | Alt+F4 (Close)",
            font=("Arial", 9),
            text_color=("#6c757d", "#bdc3c7")
        )
        controls_label.pack(pady=8)
        
        # Responsive status indicator
        self.responsive_status = ctk.CTkLabel(
            controls_frame,
            text="Responsive Mode: Active",
            font=("Arial", 8),
            text_color=("#28a745", "#28a745")
        )
        self.responsive_status.pack(pady=(0, 8))
    
    def create_register_tab(self, parent):
        """Create modern register tab"""
        # Register header
        register_header = ctk.CTkLabel(
            parent,
            text="Student Performance Registration",
            font=("Arial", 18, "bold"),
            text_color=("#2c3e50", "#ecf0f1")
        )
        register_header.pack(pady=(15, 10))
        
        # Subtitle
        subtitle_label = ctk.CTkLabel(
            parent,
            text="Create new account",
            font=("Arial", 14),
            text_color=("#7f8c8d", "#bdc3c7")
        )
        subtitle_label.pack(pady=(0, 25))
        
        # Registration form container - centered and responsive
        form_frame = ctk.CTkFrame(parent, corner_radius=10, fg_color="transparent")
        form_frame.pack(pady=10, padx=20, fill="both", expand=True)
        
        # Create a centered container for form elements
        center_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        center_frame.pack(expand=True)
        
        # Username field
        username_label = ctk.CTkLabel(center_frame, text="Username:", font=("Arial", 12))
        username_label.pack(pady=(10, 2), anchor="w")
        
        self.reg_username = ctk.CTkEntry(
            center_frame, 
            width=320, 
            height=40,
            font=("Arial", 12),
            placeholder_text="Choose a username",
            corner_radius=8
        )
        self.reg_username.pack(pady=(0, 10))
        
        # Password field
        password_label = ctk.CTkLabel(center_frame, text="Password:", font=("Arial", 12))
        password_label.pack(pady=(0, 2), anchor="w")
        
        self.reg_password = ctk.CTkEntry(
            center_frame, 
            width=320, 
            height=40,
            font=("Arial", 12),
            placeholder_text="Create a password",
            show="•",
            corner_radius=8
        )
        self.reg_password.pack(pady=(0, 10))
        
        # Confirm password field
        confirm_label = ctk.CTkLabel(center_frame, text="Confirm Password:", font=("Arial", 12))
        confirm_label.pack(pady=(0, 2), anchor="w")
        
        self.reg_confirm = ctk.CTkEntry(
            center_frame, 
            width=320, 
            height=40,
            font=("Arial", 12),
            placeholder_text="Confirm your password",
            show="•",
            corner_radius=8
        )
        self.reg_confirm.pack(pady=(0, 10))
        
        # Role selection
        role_label = ctk.CTkLabel(center_frame, text="Role:", font=("Arial", 12))
        role_label.pack(pady=(0, 2), anchor="w")
        
        self.reg_role = ctk.CTkComboBox(
            center_frame,
            values=["teacher", "student"],
            width=320,
            height=40,
            font=("Arial", 12),
            corner_radius=8,
            state="readonly"
        )
        self.reg_role.pack(pady=(0, 15))
        
        # Modern register button - positioned right after form fields
        self.register_btn = ctk.CTkButton(
            center_frame,
            text="Register",
            command=self.register,
            width=320,
            height=45,
            font=("Arial", 14, "bold"),
            corner_radius=8,
            fg_color="#3498db",
            hover_color="#2980b9"
        )
        self.register_btn.pack(pady=(5, 10))
        
        # Confirmation button (initially hidden)
        self.confirm_btn = ctk.CTkButton(
            center_frame,
            text="✓ Registration Confirmed - Go to Login",
            command=self.go_to_login,
            width=320,
            height=45,
            font=("Arial", 14, "bold"),
            corner_radius=8,
            fg_color="#27ae60",
            hover_color="#229954"
        )
        # Don't pack initially - will be shown after successful registration
        
        # Store center_frame reference for later use
        self.reg_center_frame = center_frame
    
    def login(self):
        """Handle login"""
        username = self.login_username.get().strip()
        password = self.login_password.get()
        
        if not username or not password:
            messagebox.showwarning("Input Error", "Enter username and password")
            return
        
        success, message = self.auth.login(username, password)
        
        if success:
            messagebox.showinfo("Success", message)
            # Debug print to confirm normalized role after login
            try:
                print(f"DEBUG: user '{username}' logged in with role: {self.auth.role}")
            except Exception:
                pass
            self.open_dashboard()
        else:
            messagebox.showerror("Login Failed", message)
    
    def register(self):
        """Handle registration"""
        username = self.reg_username.get().strip()
        password = self.reg_password.get()
        confirm = self.reg_confirm.get()
        role = self.reg_role.get()
        
        if not all([username, password, confirm, role]):
            messagebox.showwarning("Input Error", "Fill in all fields")
            return
        
        if password != confirm:
            messagebox.showerror("Error", "Passwords do not match")
            return
        
        if len(password) < 6:
            messagebox.showerror("Error", "Password must be at least 6 characters")
            return
        
        success, message = self.auth.register_user(username, password, role)
        
        if success:
            messagebox.showinfo("Success", message)
            # Clear form fields
            self.reg_username.delete(0, "end")
            self.reg_password.delete(0, "end")
            self.reg_confirm.delete(0, "end")
            self.reg_role.set("")
            
            # Show confirmation button and hide register button
            self.show_registration_confirmation()
        else:
            messagebox.showerror("Registration Failed", message)
    
    def show_registration_confirmation(self):
        """Show confirmation button after successful registration"""
        # Hide the register button
        self.register_btn.pack_forget()
        
        # Show success message
        success_label = ctk.CTkLabel(
            self.reg_center_frame,
            text="✅ Registration Successful!",
            font=("Arial", 14, "bold"),
            text_color="#27ae60"
        )
        success_label.pack(pady=(5, 10))
        
        # Show confirmation button
        self.confirm_btn.pack(pady=(5, 20))
        
        # Store success label reference for cleanup
        self.success_label = success_label
    
    def go_to_login(self):
        """Switch to login tab after registration confirmation"""
        # Clean up confirmation elements
        if hasattr(self, 'success_label'):
            self.success_label.destroy()
        self.confirm_btn.pack_forget()
        
        # Show register button again
        self.register_btn.pack(pady=(5, 10))
        
        # Switch to login tab
        self.tab_view.set("Login")
        
        # Focus on username field in login tab
        self.root.after(100, lambda: self.login_username.focus())
    
    def open_dashboard(self):
        """Open main dashboard"""
        # Use the main app dashboard (dashboard_setup) which contains full role-based views
        from dashboard_setup import Dashboard
        import tkinter as tk
        
        self.root.withdraw()
        dashboard_root = tk.Toplevel(self.root)
        Dashboard(dashboard_root, self.auth, self.root)

if __name__ == "__main__":
    root = ctk.CTk()
    
    # Ensure window decorations are enabled before creating LoginWindow
    try:
        root.wm_overrideredirect(False)  # Ensure window decorations
        root.wm_resizable(True, True)    # Enable resizing
    except Exception:
        pass
    
    LoginWindow(root)
    root.mainloop()

        