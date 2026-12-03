
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, colorchooser
import qrcode
from PIL import Image, ImageTk, ImageDraw
import os
import json
import re
import base64
import io
from datetime import datetime
from urllib.parse import quote


# ============================================================
# AVI QR STUDIO
# Advanced QR Generator + IMAGE -> QR
# ============================================================

APP_TITLE = "AVI QR STUDIO"
HISTORY_FILE = "qr_history.json"

BG = "#080B12"
PANEL = "#101622"
PANEL_2 = "#151D2C"
TEXT = "#EAF2FF"
MUTED = "#8795AA"
ACCENT = "#00E5FF"
ACCENT_2 = "#7C4DFF"
SUCCESS = "#00E676"
DANGER = "#FF4569"
WARNING = "#FFC107"


class QRStudio:

    def __init__(self, root):

        self.root = root

        self.root.title(APP_TITLE)
        self.root.geometry("1200x780")
        self.root.minsize(1080, 700)
        self.root.configure(bg=BG)

        # QR
        self.qr_image = None
        self.qr_preview = None

        # Logo
        self.logo_path = None
        self.logo_enabled = False

        # Colors
        self.fg_color = "#000000"
        self.bg_color = "#FFFFFF"

        # Image mode
        self.image_path = None
        self.image_preview = None
        self.image_data = None

        # History
        self.history = self.load_history()

        self.create_variables()
        self.setup_style()
        self.build_ui()
        self.update_form()

    # ========================================================
    # VARIABLES
    # ========================================================

    def create_variables(self):

        self.qr_type = tk.StringVar(value="URL")

        # URL
        self.url_var = tk.StringVar()

        # TEXT
        self.text_var = tk.StringVar()

        # WIFI
        self.wifi_ssid = tk.StringVar()
        self.wifi_password = tk.StringVar()
        self.wifi_security = tk.StringVar(value="WPA")
        self.wifi_hidden = tk.BooleanVar(value=False)

        # CONTACT
        self.contact_name = tk.StringVar()
        self.contact_phone = tk.StringVar()
        self.contact_email = tk.StringVar()
        self.contact_org = tk.StringVar()
        self.contact_url = tk.StringVar()

        # EMAIL
        self.email_to = tk.StringVar()
        self.email_subject = tk.StringVar()

        # PHONE
        self.phone_number = tk.StringVar()

        # IMAGE
        self.image_quality = tk.IntVar(value=35)
        self.image_size = tk.IntVar(value=180)

        self.status_var = tk.StringVar(
            value="● READY"
        )

    # ========================================================
    # STYLE
    # ========================================================

    def setup_style(self):

        style = ttk.Style()

        try:
            style.theme_use("clam")
        except:
            pass

        style.configure(
            "TCombobox",
            fieldbackground=PANEL_2,
            background=PANEL_2,
            foreground=TEXT,
            arrowcolor=ACCENT
        )

        style.map(
            "TCombobox",
            fieldbackground=[
                ("readonly", PANEL_2)
            ],
            foreground=[
                ("readonly", TEXT)
            ]
        )

    # ========================================================
    # MAIN UI
    # ========================================================

    def build_ui(self):

        # ---------------- HEADER ----------------

        header = tk.Frame(
            self.root,
            bg=BG
        )

        header.pack(
            fill="x",
            padx=25,
            pady=(18, 8)
        )

        tk.Label(
            header,
            text="AVI",
            fg=ACCENT,
            bg=BG,
            font=("Segoe UI", 25, "bold")
        ).pack(side="left")

        tk.Label(
            header,
            text=" QR STUDIO",
            fg=TEXT,
            bg=BG,
            font=("Segoe UI", 25, "bold")
        ).pack(side="left")

        tk.Label(
            header,
            text="ADVANCED QR GENERATOR",
            fg=MUTED,
            bg=BG,
            font=("Segoe UI", 9, "bold")
        ).pack(
            side="right",
            pady=10
        )

        # ---------------- MAIN ----------------

        main = tk.Frame(
            self.root,
            bg=BG
        )

        main.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=10
        )

        # LEFT
        left = tk.Frame(
            main,
            bg=PANEL,
            highlightbackground="#202A3D",
            highlightthickness=1
        )

        left.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 10)
        )

        # RIGHT
        right = tk.Frame(
            main,
            bg=PANEL,
            width=390,
            highlightbackground="#202A3D",
            highlightthickness=1
        )

        right.pack(
            side="right",
            fill="both",
            padx=(10, 0)
        )

        right.pack_propagate(False)

        self.build_input_panel(left)
        self.build_preview_panel(right)

    # ========================================================
    # INPUT PANEL
    # ========================================================

    def build_input_panel(self, parent):

        tk.Label(
            parent,
            text="CREATE QR",
            fg=TEXT,
            bg=PANEL,
            font=("Segoe UI", 17, "bold")
        ).pack(
            anchor="w",
            padx=25,
            pady=(22, 12)
        )

        tk.Label(
            parent,
            text="QR TYPE",
            fg=MUTED,
            bg=PANEL,
            font=("Segoe UI", 9, "bold")
        ).pack(
            anchor="w",
            padx=25
        )

        self.type_combo = ttk.Combobox(
            parent,
            textvariable=self.qr_type,
            values=[
                "URL",
                "TEXT",
                "Wi-Fi",
                "CONTACT / vCard",
                "EMAIL",
                "PHONE",
                "IMAGE → QR"
            ],
            state="readonly",
            font=("Segoe UI", 11)
        )

        self.type_combo.pack(
            fill="x",
            padx=25,
            pady=(5, 12)
        )

        self.type_combo.bind(
            "<<ComboboxSelected>>",
            lambda e: self.update_form()
        )

        self.form_frame = tk.Frame(
            parent,
            bg=PANEL
        )

        self.form_frame.pack(
            fill="both",
            expand=True,
            padx=25
        )

        # ---------------- DESIGN ----------------

        design = tk.Frame(
            parent,
            bg=PANEL_2
        )

        design.pack(
            fill="x",
            padx=20,
            pady=10
        )

        tk.Label(
            design,
            text="QR DESIGN",
            fg=ACCENT,
            bg=PANEL_2,
            font=("Segoe UI", 9, "bold")
        ).grid(
            row=0,
            column=0,
            columnspan=4,
            sticky="w",
            padx=12,
            pady=8
        )

        tk.Label(
            design,
            text="QR COLOR",
            fg=MUTED,
            bg=PANEL_2
        ).grid(
            row=1,
            column=0,
            padx=8
        )

        self.fg_button = tk.Button(
            design,
            text=" BLACK ",
            bg=self.fg_color,
            fg="white",
            relief="flat",
            command=self.choose_fg
        )

        self.fg_button.grid(
            row=1,
            column=1,
            padx=5
        )

        tk.Label(
            design,
            text="BACKGROUND",
            fg=MUTED,
            bg=PANEL_2
        ).grid(
            row=1,
            column=2,
            padx=8
        )

        self.bg_button = tk.Button(
            design,
            text=" WHITE ",
            bg=self.bg_color,
            fg="black",
            relief="flat",
            command=self.choose_bg
        )

        self.bg_button.grid(
            row=1,
            column=3,
            padx=5
        )

        tk.Button(
            design,
            text="ADD LOGO",
            command=self.select_logo,
            bg=ACCENT_2,
            fg="white",
            relief="flat"
        ).grid(
            row=2,
            column=0,
            columnspan=4,
            pady=10
        )

        # ---------------- GENERATE ----------------

        tk.Button(
            parent,
            text="⚡  GENERATE QR CODE",
            command=self.generate_qr,
            bg=ACCENT,
            fg="#001015",
            font=("Segoe UI", 11, "bold"),
            relief="flat",
            cursor="hand2",
            pady=12
        ).pack(
            fill="x",
            padx=25,
            pady=(5, 18)
        )

    # ========================================================
    # PREVIEW PANEL
    # ========================================================

    def build_preview_panel(self, parent):

        tk.Label(
            parent,
            text="LIVE PREVIEW",
            fg=TEXT,
            bg=PANEL,
            font=("Segoe UI", 17, "bold")
        ).pack(
            anchor="w",
            padx=25,
            pady=(22, 5)
        )

        tk.Label(
            parent,
            text="Generated QR code",
            fg=MUTED,
            bg=PANEL
        ).pack(
            anchor="w",
            padx=25
        )

        self.preview_area = tk.Frame(
            parent,
            bg="white",
            width=330,
            height=330
        )

        self.preview_area.pack(
            pady=20
        )

        self.preview_area.pack_propagate(False)

        self.preview_label = tk.Label(
            self.preview_area,
            text="NO QR CODE",
            bg="white",
            fg="#777777",
            font=("Segoe UI", 12, "bold")
        )

        self.preview_label.place(
            relx=0.5,
            rely=0.5,
            anchor="center"
        )

        # SAVE
        tk.Button(
            parent,
            text="SAVE QR IMAGE",
            command=self.save_qr,
            bg=SUCCESS,
            fg="#00150A",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            pady=10
        ).pack(
            fill="x",
            padx=25
        )

        # HISTORY
        tk.Button(
            parent,
            text="VIEW QR HISTORY",
            command=self.show_history,
            bg=PANEL_2,
            fg=TEXT,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            pady=10
        ).pack(
            fill="x",
            padx=25,
            pady=10
        )

        tk.Label(
            parent,
            textvariable=self.status_var,
            fg=ACCENT,
            bg=PANEL,
            font=("Segoe UI", 9, "bold")
        ).pack(
            pady=10
        )

    # ========================================================
    # FORM UPDATE
    # ========================================================

    def update_form(self):

        for widget in self.form_frame.winfo_children():
            widget.destroy()

        qr_type = self.qr_type.get()

        if qr_type == "URL":
            self.create_url_form()

        elif qr_type == "TEXT":
            self.create_text_form()

        elif qr_type == "Wi-Fi":
            self.create_wifi_form()

        elif qr_type == "CONTACT / vCard":
            self.create_contact_form()

        elif qr_type == "EMAIL":
            self.create_email_form()

        elif qr_type == "PHONE":
            self.create_phone_form()

        elif qr_type == "IMAGE → QR":
            self.create_image_form()

    # ========================================================
    # HELPERS
    # ========================================================

    def field_label(self, text):

        tk.Label(
            self.form_frame,
            text=text,
            fg=MUTED,
            bg=PANEL,
            font=("Segoe UI", 9, "bold")
        ).pack(
            anchor="w",
            pady=(7, 3)
        )

    def entry(self, variable):

        return tk.Entry(
            self.form_frame,
            textvariable=variable,
            bg=PANEL_2,
            fg=TEXT,
            insertbackground=ACCENT,
            relief="flat",
            font=("Segoe UI", 11)
        )

    # ========================================================
    # URL FORM
    # ========================================================

    def create_url_form(self):

        self.field_label("WEBSITE URL")

        self.entry(
            self.url_var
        ).pack(
            fill="x",
            ipady=9
        )

    # ========================================================
    # TEXT FORM
    # ========================================================

    def create_text_form(self):

        self.field_label("TEXT / INFORMATION")

        self.text_box = tk.Text(
            self.form_frame,
            height=8,
            bg=PANEL_2,
            fg=TEXT,
            insertbackground=ACCENT,
            relief="flat",
            font=("Segoe UI", 11)
        )

        self.text_box.pack(
            fill="both"
        )

    # ========================================================
    # WIFI FORM
    # ========================================================

    def create_wifi_form(self):

        self.field_label("WI-FI SSID")

        self.entry(
            self.wifi_ssid
        ).pack(
            fill="x",
            ipady=6
        )

        self.field_label("PASSWORD")

        self.entry(
            self.wifi_password
        ).pack(
            fill="x",
            ipady=6
        )

        self.field_label("SECURITY")

        ttk.Combobox(
            self.form_frame,
            textvariable=self.wifi_security,
            values=[
                "WPA",
                "WEP",
                "nopass"
            ],
            state="readonly"
        ).pack(
            fill="x"
        )

        tk.Checkbutton(
            self.form_frame,
            text="Hidden Network",
            variable=self.wifi_hidden,
            bg=PANEL,
            fg=TEXT,
            selectcolor=PANEL_2,
            activebackground=PANEL,
            activeforeground=TEXT
        ).pack(
            anchor="w",
            pady=7
        )

    # ========================================================
    # CONTACT FORM
    # ========================================================

    def create_contact_form(self):

        fields = [
            ("FULL NAME", self.contact_name),
            ("PHONE", self.contact_phone),
            ("EMAIL", self.contact_email),
            ("ORGANIZATION", self.contact_org),
            ("WEBSITE", self.contact_url)
        ]

        for title, variable in fields:

            self.field_label(title)

            self.entry(
                variable
            ).pack(
                fill="x",
                ipady=4
            )

    # ========================================================
    # EMAIL FORM
    # ========================================================

    def create_email_form(self):

        self.field_label("EMAIL ADDRESS")

        self.entry(
            self.email_to
        ).pack(
            fill="x",
            ipady=7
        )

        self.field_label("SUBJECT")

        self.entry(
            self.email_subject
        ).pack(
            fill="x",
            ipady=7
        )

        self.field_label("MESSAGE")

        self.email_body_box = tk.Text(
            self.form_frame,
            height=5,
            bg=PANEL_2,
            fg=TEXT,
            insertbackground=ACCENT,
            relief="flat",
            font=("Segoe UI", 10)
        )

        self.email_body_box.pack(
            fill="both"
        )

    # ========================================================
    # PHONE FORM
    # ========================================================

    def create_phone_form(self):

        self.field_label("PHONE NUMBER")

        self.entry(
            self.phone_number
        ).pack(
            fill="x",
            ipady=9
        )

    # ========================================================
    # IMAGE FORM
    # ========================================================

    def create_image_form(self):

        tk.Label(
            self.form_frame,
            text="IMAGE → QR",
            fg=ACCENT,
            bg=PANEL,
            font=("Segoe UI", 13, "bold")
        ).pack(
            anchor="w",
            pady=(5, 3)
        )

        tk.Label(
            self.form_frame,
            text=(
                "Select an image. The app will resize and "
                "compress it before encoding it into the QR."
            ),
            fg=MUTED,
            bg=PANEL,
            wraplength=520,
            justify="left"
        ).pack(
            anchor="w",
            pady=(0, 12)
        )

        tk.Button(
            self.form_frame,
            text="📁  SELECT IMAGE",
            command=self.select_image,
            bg=ACCENT_2,
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=15,
            pady=10
        ).pack(
            anchor="w"
        )

        self.image_name_label = tk.Label(
            self.form_frame,
            text="No image selected",
            fg=MUTED,
            bg=PANEL,
            font=("Segoe UI", 9)
        )

        self.image_name_label.pack(
            anchor="w",
            pady=8
        )

        # Image thumbnail
        self.image_display = tk.Label(
            self.form_frame,
            text="IMAGE PREVIEW",
            bg=PANEL_2,
            fg=MUTED,
            width=25,
            height=8
        )

        self.image_display.pack(
            fill="x",
            pady=8
        )

        # Size
        tk.Label(
            self.form_frame,
            text="MAX IMAGE SIZE",
            fg=MUTED,
            bg=PANEL,
            font=("Segoe UI", 9, "bold")
        ).pack(
            anchor="w",
            pady=(8, 2)
        )

        size_frame = tk.Frame(
            self.form_frame,
            bg=PANEL
        )

        size_frame.pack(
            fill="x"
        )

        tk.Scale(
            size_frame,
            from_=80,
            to=300,
            variable=self.image_size,
            orient="horizontal",
            bg=PANEL,
            fg=TEXT,
            highlightthickness=0,
            troughcolor=PANEL_2,
            activebackground=ACCENT,
            length=350
        ).pack(
            side="left"
        )

        # Quality
        tk.Label(
            self.form_frame,
            text="JPEG QUALITY",
            fg=MUTED,
            bg=PANEL,
            font=("Segoe UI", 9, "bold")
        ).pack(
            anchor="w",
            pady=(8, 2)
        )

        tk.Scale(
            self.form_frame,
            from_=10,
            to=70,
            variable=self.image_quality,
            orient="horizontal",
            bg=PANEL,
            fg=TEXT,
            highlightthickness=0,
            troughcolor=PANEL_2,
            activebackground=ACCENT,
            length=350
        ).pack(
            anchor="w"
        )

        tk.Label(
            self.form_frame,
            text=(
                "⚠ QR codes have limited capacity. "
                "Large images may not fit into a single QR."
            ),
            fg=WARNING,
            bg=PANEL,
            wraplength=500,
            justify="left"
        ).pack(
            anchor="w",
            pady=12
        )

    # ========================================================
    # IMAGE SELECT
    # ========================================================

    def select_image(self):

        path = filedialog.askopenfilename(
            title="Select Image",
            filetypes=[
                (
                    "Image Files",
                    "*.png *.jpg *.jpeg *.webp *.bmp"
                ),
                ("All Files", "*.*")
            ]
        )

        if not path:
            return

        try:

            image = Image.open(path)

            self.image_path = path

            self.image_name_label.config(
                text=os.path.basename(path),
                fg=SUCCESS
            )

            # Preview
            preview = image.copy()
            preview.thumbnail((300, 160))

            self.image_preview = ImageTk.PhotoImage(
                preview
            )

            self.image_display.config(
                image=self.image_preview,
                text=""
            )

            self.status_var.set(
                "● IMAGE SELECTED"
            )

        except Exception as e:

            messagebox.showerror(
                "Image Error",
                f"Could not open image:\n{e}"
            )

    # ========================================================
    # IMAGE COMPRESSION
    # ========================================================

    def compress_image_for_qr(self):

        if not self.image_path:

            raise ValueError(
                "Please select an image first."
            )

        image = Image.open(
            self.image_path
        ).convert("RGB")

        max_size = self.image_size.get()

        # Resize
        image.thumbnail(
            (max_size, max_size),
            Image.Resampling.LANCZOS
        )

        # JPEG compression
        buffer = io.BytesIO()

        quality = self.image_quality.get()

        image.save(
            buffer,
            format="JPEG",
            quality=quality,
            optimize=True
        )

        raw_bytes = buffer.getvalue()

        # Base64
        encoded = base64.b64encode(
            raw_bytes
        ).decode("ascii")

        return encoded, len(raw_bytes)

    # ========================================================
    # QR DATA
    # ========================================================

    def get_qr_data(self):

        qr_type = self.qr_type.get()

        # ---------------- URL ----------------

        if qr_type == "URL":

            value = self.url_var.get().strip()

            if not value:
                raise ValueError(
                    "Please enter a URL."
                )

            if not re.match(
                r"^https?://",
                value,
                re.IGNORECASE
            ):
                value = "https://" + value

            return value

        # ---------------- TEXT ----------------

        if qr_type == "TEXT":

            value = self.text_box.get(
                "1.0",
                tk.END
            ).strip()

            if not value:
                raise ValueError(
                    "Please enter some text."
                )

            return value

        # ---------------- WIFI ----------------

        if qr_type == "Wi-Fi":

            ssid = self.wifi_ssid.get().strip()
            password = self.wifi_password.get()
            security = self.wifi_security.get()

            if not ssid:
                raise ValueError(
                    "Please enter the Wi-Fi SSID."
                )

            hidden = (
                "true"
                if self.wifi_hidden.get()
                else "false"
            )

            return (
                f"WIFI:T:{security};"
                f"S:{ssid};"
                f"P:{password};"
                f"H:{hidden};;"
            )

        # ---------------- CONTACT ----------------

        if qr_type == "CONTACT / vCard":

            name = self.contact_name.get().strip()
            phone = self.contact_phone.get().strip()
            email = self.contact_email.get().strip()
            org = self.contact_org.get().strip()
            url = self.contact_url.get().strip()

            if not name:
                raise ValueError(
                    "Please enter the contact name."
                )

            return (
                "BEGIN:VCARD\n"
                "VERSION:3.0\n"
                f"FN:{name}\n"
                f"TEL:{phone}\n"
                f"EMAIL:{email}\n"
                f"ORG:{org}\n"
                f"URL:{url}\n"
                "END:VCARD"
            )

        # ---------------- EMAIL ----------------

        if qr_type == "EMAIL":

            email = self.email_to.get().strip()
            subject = self.email_subject.get().strip()

            body = self.email_body_box.get(
                "1.0",
                tk.END
            ).strip()

            if not email:
                raise ValueError(
                    "Please enter an email address."
                )

            return (
                f"mailto:{email}"
                f"?subject={quote(subject)}"
                f"&body={quote(body)}"
            )

        # ---------------- PHONE ----------------

        if qr_type == "PHONE":

            number = self.phone_number.get().strip()

            if not number:
                raise ValueError(
                    "Please enter a phone number."
                )

            return f"tel:{number}"

        # ---------------- IMAGE ----------------

        if qr_type == "IMAGE → QR":

            encoded, byte_size = (
                self.compress_image_for_qr()
            )

            # Prefix tells our app that this is image data
            data = (
                "NEXUS_IMAGE_V1:"
                + encoded
            )

            self.image_data = data

            return data

    # ========================================================
    # COLOR
    # ========================================================

    def choose_fg(self):

        color = colorchooser.askcolor(
            title="Choose QR Color"
        )[1]

        if color:

            self.fg_color = color

            self.fg_button.config(
                bg=color
            )

    def choose_bg(self):

        color = colorchooser.askcolor(
            title="Choose Background Color"
        )[1]

        if color:

            self.bg_color = color

            self.bg_button.config(
                bg=color
            )

    # ========================================================
    # LOGO
    # ========================================================

    def select_logo(self):

        path = filedialog.askopenfilename(
            title="Select QR Logo",
            filetypes=[
                (
                    "Image Files",
                    "*.png *.jpg *.jpeg"
                )
            ]
        )

        if path:

            self.logo_path = path
            self.logo_enabled = True

            messagebox.showinfo(
                "Logo Selected",
                "Logo selected successfully."
            )

    # ========================================================
    # GENERATE QR
    # ========================================================

    def generate_qr(self):

        try:

            data = self.get_qr_data()

            # IMAGE SIZE CHECK
            if self.qr_type.get() == "IMAGE → QR":

                # Very large payload warning
                if len(data) > 5000:

                    answer = messagebox.askyesno(
                        "Large Image",
                        (
                            "This image produces a large QR payload.\n\n"
                            "The QR may become difficult to scan.\n\n"
                            "Do you want to continue?"
                        )
                    )

                    if not answer:
                        return

            qr = qrcode.QRCode(
                version=None,
                error_correction=qrcode.constants.ERROR_CORRECT_H,
                box_size=8,
                border=4
            )

            qr.add_data(data)

            qr.make(
                fit=True
            )

            image = qr.make_image(
                fill_color=self.fg_color,
                back_color=self.bg_color
            ).convert("RGB")

            # ---------------- LOGO ----------------

            if self.logo_enabled and self.logo_path:

                logo = Image.open(
                    self.logo_path
                ).convert("RGBA")

                qr_width, qr_height = image.size

                logo_size = min(
                    qr_width,
                    qr_height
                ) // 5

                logo.thumbnail(
                    (logo_size, logo_size)
                )

                x = (
                    qr_width -
                    logo.width
                ) // 2

                y = (
                    qr_height -
                    logo.height
                ) // 2

                draw = ImageDraw.Draw(
                    image
                )

                padding = 10

                draw.rounded_rectangle(
                    [
                        x - padding,
                        y - padding,
                        x + logo.width + padding,
                        y + logo.height + padding
                    ],
                    radius=10,
                    fill=self.bg_color
                )

                image.paste(
                    logo,
                    (x, y),
                    logo
                )

            self.qr_image = image

            # ---------------- PREVIEW ----------------

            preview = image.copy()

            preview.thumbnail(
                (310, 310)
            )

            self.qr_preview = ImageTk.PhotoImage(
                preview
            )

            self.preview_label.config(
                image=self.qr_preview,
                text=""
            )

            # ---------------- STATUS ----------------

            if self.qr_type.get() == "IMAGE → QR":

                size_kb = len(
                    data.encode("utf-8")
                ) / 1024

                self.status_var.set(
                    f"● IMAGE QR GENERATED • "
                    f"{size_kb:.1f} KB DATA"
                )

            else:

                self.status_var.set(
                    "● QR GENERATED SUCCESSFULLY"
                )

            # ---------------- HISTORY ----------------

            self.add_history(
                self.qr_type.get(),
                data
            )

        except Exception as e:

            messagebox.showerror(
                "QR Generation Error",
                (
                    "Could not generate this QR code.\n\n"
                    f"{e}\n\n"
                    "For Image → QR, try a smaller image "
                    "or lower image quality."
                )
            )

    # ========================================================
    # SAVE QR
    # ========================================================

    def save_qr(self):

        if self.qr_image is None:

            messagebox.showwarning(
                "No QR",
                "Generate a QR code first."
            )

            return

        path = filedialog.asksaveasfilename(
            title="Save QR Code",
            defaultextension=".png",
            filetypes=[
                ("PNG Image", "*.png"),
                ("JPEG Image", "*.jpg"),
                ("All Files", "*.*")
            ]
        )

        if path:

            try:

                self.qr_image.save(
                    path
                )

                self.status_var.set(
                    "● QR IMAGE SAVED"
                )

                messagebox.showinfo(
                    "Saved",
                    (
                        "QR code saved successfully!\n\n"
                        + path
                    )
                )

            except Exception as e:

                messagebox.showerror(
                    "Save Error",
                    str(e)
                )

    # ========================================================
    # HISTORY
    # ========================================================

    def load_history(self):

        if not os.path.exists(
            HISTORY_FILE
        ):
            return []

        try:

            with open(
                HISTORY_FILE,
                "r",
                encoding="utf-8"
            ) as file:

                return json.load(file)

        except:

            return []

    def save_history_file(self):

        try:

            with open(
                HISTORY_FILE,
                "w",
                encoding="utf-8"
            ) as file:

                json.dump(
                    self.history,
                    file,
                    indent=4
                )

        except:
            pass

    def add_history(
        self,
        qr_type,
        data
    ):

        item = {
            "type": qr_type,
            "data": data,
            "time": datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )
        }

        self.history.insert(
            0,
            item
        )

        self.history = self.history[:50]

        self.save_history_file()

    # ========================================================
    # HISTORY WINDOW
    # ========================================================

    def show_history(self):

        window = tk.Toplevel(
            self.root
        )

        window.title(
            "NEXUS QR HISTORY"
        )

        window.geometry(
            "900x560"
        )

        window.configure(
            bg=BG
        )

        tk.Label(
            window,
            text="QR HISTORY",
            fg=ACCENT,
            bg=BG,
            font=("Segoe UI", 20, "bold")
        ).pack(
            anchor="w",
            padx=25,
            pady=20
        )

        frame = tk.Frame(
            window,
            bg=PANEL
        )

        frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=(0, 15)
        )

        listbox = tk.Listbox(
            frame,
            bg=PANEL_2,
            fg=TEXT,
            selectbackground=ACCENT_2,
            selectforeground="white",
            font=("Consolas", 10),
            relief="flat"
        )

        listbox.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=15
        )

        for item in self.history:

            preview = item["data"]

            if item["type"] == "IMAGE → QR":
                preview = "[IMAGE DATA]"

            elif len(preview) > 70:
                preview = (
                    preview[:70]
                    + "..."
                )

            listbox.insert(
                tk.END,
                (
                    f'{item["time"]} | '
                    f'{item["type"]} | '
                    f'{preview}'
                )
            )

        buttons = tk.Frame(
            window,
            bg=BG
        )

        buttons.pack(
            fill="x",
            padx=20,
            pady=10
        )

        def copy_selected():

            selection = listbox.curselection()

            if not selection:
                return

            item = self.history[
                selection[0]
            ]

            self.root.clipboard_clear()

            self.root.clipboard_append(
                item["data"]
            )

            messagebox.showinfo(
                "Copied",
                "QR data copied."
            )

        def clear_history():

            answer = messagebox.askyesno(
                "Clear History",
                "Delete all QR history?"
            )

            if answer:

                self.history = []

                self.save_history_file()

                listbox.delete(
                    0,
                    tk.END
                )

        tk.Button(
            buttons,
            text="COPY SELECTED",
            command=copy_selected,
            bg=ACCENT,
            fg="#001015",
            relief="flat",
            padx=18,
            pady=8
        ).pack(
            side="left"
        )

        tk.Button(
            buttons,
            text="CLEAR HISTORY",
            command=clear_history,
            bg=DANGER,
            fg="white",
            relief="flat",
            padx=18,
            pady=8
        ).pack(
            side="right"
        )


# ============================================================
# START
# ============================================================

if __name__ == "__main__":

    root = tk.Tk()

    app = QRStudio(
        root
    )

    root.mainloop()
