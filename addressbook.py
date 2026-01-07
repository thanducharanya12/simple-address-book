import sys
import sqlite3
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QTextEdit, QListWidget, QListWidgetItem,
    QMessageBox, QFrame, QDialog
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt

# ================= Contact Dialog =================
class ContactDialog(QDialog):
    def _init_(self, contact, parent=None):
        super()._init_(parent)
        self.contact = contact
        self.setWindowTitle("👤 Contact Details")
        self.setFixedSize(500, 500)
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(10)

        # Top Half: Circle + Logos
        top_frame = QFrame()
        top_frame.setStyleSheet("background-color: #E6E6FA; border-radius: 15px;")
        top_layout = QVBoxLayout()
        top_layout.setAlignment(Qt.AlignCenter)

        # Circle avatar (wrapped in QWidget to center properly)
        circle_widget = QWidget()
        circle_layout = QVBoxLayout()
        circle_layout.setAlignment(Qt.AlignCenter)
        first_letter = self.contact['name'][0].upper() if self.contact['name'] else "?"
        circle = QLabel(first_letter)
        circle.setFixedSize(120, 120)
        circle.setAlignment(Qt.AlignCenter)
        circle.setStyleSheet("""
            background-color: #98FB98;
            border-radius: 60px;
            font-size: 48px;
            font-weight: bold;
            color: white;
        """)
        circle_layout.addWidget(circle)
        circle_widget.setLayout(circle_layout)
        top_layout.addWidget(circle_widget)
        top_layout.addSpacing(15)

        # Logos
        logos_layout = QHBoxLayout()
        logos_layout.setSpacing(25)
        logos_layout.setAlignment(Qt.AlignCenter)
        for logo in ["📞", "💬", "🎥", "📧"]:
            lbl = QLabel(logo)
            lbl.setFont(QFont("Segoe UI Emoji", 28))
            logos_layout.addWidget(lbl)
        top_layout.addLayout(logos_layout)
        top_frame.setLayout(top_layout)

        # Bottom Half: Contact Details
        bottom_frame = QFrame()
        bottom_frame.setStyleSheet("background-color: #F0FFF0; border-radius: 15px;")
        bottom_layout = QVBoxLayout()
        bottom_layout.setAlignment(Qt.AlignTop | Qt.AlignHCenter)
        bottom_layout.setSpacing(10)

        # Name
        name_label = QLabel(self.contact['name'])
        name_label.setFont(QFont("Segoe UI", 22, QFont.Bold))
        name_label.setAlignment(Qt.AlignCenter)
        bottom_layout.addWidget(name_label)

        # Phone
        phone_label = QLabel(f"📞 {self.contact['phone']}")
        phone_label.setFont(QFont("Segoe UI", 16))
        phone_label.setAlignment(Qt.AlignCenter)
        bottom_layout.addWidget(phone_label)

        # Email
        email_label = QLabel(f"✉ {self.contact['email']}")
        email_label.setFont(QFont("Segoe UI", 16))
        email_label.setAlignment(Qt.AlignCenter)
        bottom_layout.addWidget(email_label)

        # Address
        address_label = QLabel(f"🏠 {self.contact['address']}")
        address_label.setFont(QFont("Segoe UI", 16))
        address_label.setAlignment(Qt.AlignCenter)
        address_label.setWordWrap(True)
        bottom_layout.addWidget(address_label)

        bottom_frame.setLayout(bottom_layout)

        # Combine Top and Bottom
        main_layout.addWidget(top_frame, 2)
        main_layout.addWidget(bottom_frame, 3)
        self.setLayout(main_layout)



# ================= Contact List Dialog =================
class ContactListDialog(QDialog):
    def _init_(self, contacts, parent=None):
        super()._init_(parent)
        self.setWindowTitle("📇 Saved Contacts")
        self.setFixedSize(400, 500)
        self.contacts = contacts
        self.parent = parent
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(10,10,10,10)

        self.list_widget = QListWidget()
        self.list_widget.setStyleSheet("""
            QListWidget::item {
                padding: 10px;
            }
            QListWidget::item:selected {
                background-color: #98FB98;
            }
        """)
        for contact in self.contacts:
            item = QListWidgetItem(contact['name'])
            self.list_widget.addItem(item)

        self.list_widget.itemClicked.connect(self.open_contact)
        layout.addWidget(self.list_widget)
        self.setLayout(layout)

    def open_contact(self, item):
        index = self.list_widget.currentRow()
        contact = self.contacts[index]
        dialog = ContactDialog(contact, self)
        dialog.exec_()


# ================= Main Window =================
class SimpleAddressBook(QWidget):
    def _init_(self):
        super()._init_()
        self.setWindowTitle("💻 Simple Address Book System")
        self.setGeometry(100, 100, 1000, 600)
        self.setStyleSheet("background-color: #E6E6FA;")
        self.contacts = []
        self.selected_index = None

        self.init_db()
        self.load_contacts_from_db()
        self.init_ui()

    def init_db(self):
        self.conn = sqlite3.connect("contacts.db")
        self.cursor = self.conn.cursor()
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS contacts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                email TEXT,
                address TEXT
            )
        """)
        self.conn.commit()

    def load_contacts_from_db(self):
        self.contacts.clear()
        self.cursor.execute("SELECT * FROM contacts")
        rows = self.cursor.fetchall()
        for row in rows:
            self.contacts.append({
                "id": row[0],
                "name": row[1],
                "phone": row[2],
                "email": row[3],
                "address": row[4]
            })

    def save_contact_to_db(self, contact, contact_id=None):
        if contact_id:
            self.cursor.execute("""
                UPDATE contacts
                SET name=?, phone=?, email=?, address=?
                WHERE id=?
            """, (contact['name'], contact['phone'], contact['email'], contact['address'], contact_id))
        else:
            self.cursor.execute("""
                INSERT INTO contacts (name, phone, email, address)
                VALUES (?, ?, ?, ?)
            """, (contact['name'], contact['phone'], contact['email'], contact['address']))
        self.conn.commit()
        self.load_contacts_from_db()

    def init_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setAlignment(Qt.AlignCenter)

        # Form container
        form_container = QFrame()
        form_container.setFixedWidth(int(self.width() * 0.75))
        form_container.setStyleSheet("background-color: #F0FFF0; border-radius: 15px;")
        form_layout = QVBoxLayout()
        form_layout.setContentsMargins(30, 30, 30, 30)
        form_layout.setSpacing(15)

        # Header with 3-dots button
        header_layout = QHBoxLayout()
        header_label = QLabel("Simple Address Book System")
        header_label.setFont(QFont("Segoe UI", 22, QFont.Bold))
        header_label.setStyleSheet("color: #32CD32;")
        header_layout.addWidget(header_label)

        self.menu_btn = QPushButton("⋮")
        self.menu_btn.setFont(QFont("Segoe UI", 20))
        self.menu_btn.setFixedSize(40, 40)
        self.menu_btn.setStyleSheet("""
            QPushButton {
                background-color: #98FB98;
                color: white;
                border-radius: 20px;
            }
            QPushButton:hover {
                background-color: #00FA9A;
            }
        """)
        self.menu_btn.clicked.connect(self.show_contact_list)
        header_layout.addStretch()
        header_layout.addWidget(self.menu_btn)

        form_layout.addLayout(header_layout)

        # Form inputs
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Full Name")
        self.name_input.setMinimumHeight(50)
        self.name_input.setFont(QFont("Segoe UI", 12))
        form_layout.addWidget(self.name_input)

        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("Phone Number")
        self.phone_input.setMinimumHeight(50)
        self.phone_input.setFont(QFont("Segoe UI", 12))
        form_layout.addWidget(self.phone_input)

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Email Address")
        self.email_input.setMinimumHeight(50)
        self.email_input.setFont(QFont("Segoe UI", 12))
        form_layout.addWidget(self.email_input)

        self.address_input = QTextEdit()
        self.address_input.setPlaceholderText("Address")
        self.address_input.setFixedHeight(90)
        self.address_input.setFont(QFont("Segoe UI", 12))
        form_layout.addWidget(self.address_input)

        self.add_btn = QPushButton("➕ Add Contact")
        self.add_btn.setStyleSheet("""
            QPushButton {
                background-color: #98FB98;
                color: white; 
                font-weight: bold; 
                border-radius: 5px;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #00FA9A;
            }
        """)
        self.add_btn.setMinimumHeight(45)
        self.add_btn.clicked.connect(self.add_or_update_contact)
        form_layout.addWidget(self.add_btn)

        form_container.setLayout(form_layout)
        main_layout.addWidget(form_container)
        self.setLayout(main_layout)

    def add_or_update_contact(self):
        name = self.name_input.text().strip()
        phone = self.phone_input.text().strip()
        email = self.email_input.text().strip()
        address = self.address_input.toPlainText().strip()

        if not name or not phone:
            QMessageBox.warning(self, "Input Error", "Name and Phone are required.")
            return

        contact = {"name": name, "phone": phone, "email": email, "address": address}

        if self.selected_index is not None:
            contact_id = self.contacts[self.selected_index]['id']
            self.save_contact_to_db(contact, contact_id)
            self.selected_index = None
            self.add_btn.setText("➕ Add Contact")
        else:
            self.save_contact_to_db(contact)

        self.clear_form()

    def clear_form(self):
        self.name_input.clear()
        self.phone_input.clear()
        self.email_input.clear()
        self.address_input.clear()

    def show_contact_list(self):
        dialog = ContactListDialog(self.contacts, self)
        dialog.exec_()


# ================= Run App =================
if __name__ == "_main_":
    app = QApplication(sys.argv)
    window = SimpleAddressBook()
    window.show()
    sys.exit(app.exec_())