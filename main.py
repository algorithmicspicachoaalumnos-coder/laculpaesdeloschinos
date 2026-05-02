from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QApplication, QWidget, QPushButton, QLabel, QListWidget, QLineEdit, QTextEdit, QInputDialog, QHBoxLayout, QVBoxLayout, QFormLayout
import os
import re

app = QApplication([])

# archivo de datos en texto plano (cada nota en una línea con separador '|||')
NOTES_FILE = "0.txt"
# carpeta para archivos individuales por nota
NOTES_DIR = "notes"
os.makedirs(NOTES_DIR, exist_ok=True)

def get_next_numbered_file(directory=".", ext=".txt"):
    """Devuelve la ruta al siguiente archivo numerado libre (1.txt, 2.txt, ...)."""
    nums = []
    for name in os.listdir(directory):
        m = re.match(r"^(\d+)\%s$" % re.escape(ext), name)
        if m:
            nums.append(int(m.group(1)))
    next_num = 1
    if nums:
        next_num = max(nums) + 1
    return os.path.join(directory, f"{next_num}{ext}")

def write_numbered_backup(title, data, directory=".", ext=".txt"):
    """Escribe una copia numerada del contenido (por ejemplo 1.txt, 2.txt...)."""
    path = get_next_numbered_file(directory, ext)
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"Title: {title}\n")
            tags = ",".join(data.get("etiquetas", []))
            if tags:
                f.write(f"Tags: {tags}\n\n")
            f.write(data.get("texto", ""))
        print(f"Created numbered backup: {path}")
    except Exception as e:
        print(f"Error creando backup numerado: {e}")

def safe_filename(title):
    # crear un nombre de archivo seguro a partir del título
    keep = "".join(c for c in title if c.isalnum() or c in (' ', '_', '-')).rstrip()
    name = keep.replace(' ', '_')
    if not name:
        name = 'note'
    return name + ".txt"

def write_single_note_file(title, data, directory=NOTES_DIR):
    filename = safe_filename(title)
    path = os.path.join(directory, filename)
    with open(path, "w", encoding="utf-8") as f:
        tags = ",".join(data.get("etiquetas", []))
        if tags:
            f.write(f"Tags: {tags}\n\n")
        f.write(data.get("texto", ""))
    print(f"Saved individual file: {path}")

def remove_single_note_file(title, directory=NOTES_DIR):
    filename = safe_filename(title)
    path = os.path.join(directory, filename)
    try:
        if os.path.exists(path):
            os.remove(path)
            print(f"Removed individual file: {path}")
    except Exception as e:
        print(f"No se pudo eliminar {path}: {e}")

def load_notes(filename=NOTES_FILE):
    notes = {}
    if not os.path.exists(filename):
        return notes
    with open(filename, "r", encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line:
                continue
            parts = line.split("|||")
            if len(parts) < 3:
                continue
            title = parts[0]
            tags = parts[1].split(",") if parts[1] else []
            text = parts[2].replace("\\n", "\n")
            notes[title] = {"texto": text, "etiquetas": tags}
    return notes

def save_notes(notes, filename=NOTES_FILE):
    with open(filename, "w", encoding="utf-8") as f:
        for title, data in notes.items():
            tags = ",".join(data.get("etiquetas", []))
            text = data.get("texto", "").replace("\n", "\\n")
            f.write(f"{title}|||{tags}|||{text}\n")


# Interfaz de la app
# parámetros de la ventana de la app
notes_win = QWidget()
notes_win.setWindowTitle('Notas inteligentes')
notes_win.resize(900, 600)

# widgets de la ventana de la app
list_notes = QListWidget()
list_notes_label = QLabel('Lista de notas')

button_note_create = QPushButton('Crear nota') #aparece una ventana con el campo “Ingresar nombre de nota”
button_note_del = QPushButton('Eliminar nota')
button_note_save = QPushButton('Guardar nota')

field_tag = QLineEdit('')
field_tag.setPlaceholderText('Ingresar etiqueta...')
field_text = QTextEdit()
button_tag_add = QPushButton('Añadir a nota')
button_tag_del = QPushButton('Remover etiqueta de nota')
button_tag_search = QPushButton('Buscar notas por etiqueta')
list_tags = QListWidget()
list_tags_label = QLabel('Lista de etiquetas')

# organizando los widgets por diseño
layout_notes = QHBoxLayout()
col_1 = QVBoxLayout()
col_1.addWidget(field_text)

col_2 = QVBoxLayout()
col_2.addWidget(list_notes_label)
col_2.addWidget(list_notes)
row_1 = QHBoxLayout()
row_1.addWidget(button_note_create)
row_1.addWidget(button_note_del)
row_2 = QHBoxLayout()
row_2.addWidget(button_note_save)
col_2.addLayout(row_1)
col_2.addLayout(row_2)

col_2.addWidget(list_tags_label)
col_2.addWidget(list_tags)
col_2.addWidget(field_tag)
row_3 = QHBoxLayout()
row_3.addWidget(button_tag_add)
row_3.addWidget(button_tag_del)
row_4 = QHBoxLayout()
row_4.addWidget(button_tag_search)

col_2.addLayout(row_3)
col_2.addLayout(row_4)

layout_notes.addLayout(col_1, stretch = 2)
layout_notes.addLayout(col_2, stretch = 1)
notes_win.setLayout(layout_notes)

# cargar notas desde 0.txt
notes = load_notes()

# Funcionalidad de la app

# Trabajando con el texto de la nota
def add_note():
    note_name, ok = QInputDialog.getText(notes_win, "Añadir nota", "Nombre de nota: ")
    if ok and note_name != "":
        notes[note_name] = {"texto" : "", "etiquetas" : []}
        list_notes.addItem(note_name)
        list_tags.clear()
        save_notes(notes)
        print(notes) 

def show_note():
    items = list_notes.selectedItems()
    if not items:
        return
    key = items[0].text()
    field_text.setText(notes[key]["texto"])
    list_tags.clear()
    list_tags.addItems(notes[key]["etiquetas"])

def save_note():
    items = list_notes.selectedItems()
    if items:
        key = items[0].text()
        notes[key]["texto"] = field_text.toPlainText()
        save_notes(notes)
        # crear/actualizar archivo .txt individual de la nota
        write_single_note_file(key, notes[key])   # mantiene tu archivo por título en /notes
        # crear copia numerada (1.txt, 2.txt, ...) en la carpeta actual
        write_numbered_backup(key, notes[key], directory=".")
        print(notes)
    else:
        print("¡La nota para guardar no está seleccionada!")

def del_note():
    items = list_notes.selectedItems()
    if items:
        key = items[0].text()
        if key in notes:
            del notes[key]
        # eliminar archivo .txt individual asociado
        remove_single_note_file(key)
        list_notes.clear()
        list_tags.clear()
        field_text.clear()
        list_notes.addItems(list(notes.keys()))
        save_notes(notes)
        print(notes)
    else:
        print("¡La nota para eliminar no está seleccionada!")

# Trabajando con etiquetas de nota
def add_tag():
    items = list_notes.selectedItems()
    if items:
        key = items[0].text()
        tag = field_tag.text().strip()
        if tag and tag not in notes[key]["etiquetas"]:
            notes[key]["etiquetas"].append(tag)
            list_tags.addItem(tag)
            field_tag.clear()
            save_notes(notes)
        print(notes)
    else:
        print("¡La nota para añadir una etiqueta no está seleccionada!")

def del_tag():
    note_items = list_notes.selectedItems()
    tag_items = list_tags.selectedItems()
    if note_items and tag_items:
        key = note_items[0].text()
        tag = tag_items[0].text()
        if tag in notes[key]["etiquetas"]:
            notes[key]["etiquetas"].remove(tag)
        list_tags.clear()
        list_tags.addItems(notes[key]["etiquetas"])
        save_notes(notes)
    else:
        print("¡La etiqueta a ser eliminada no está seleccionada!")

def search_tag():
    tag = field_tag.text().strip()
    if button_tag_search.text() == "Buscar notas por etiqueta" and tag:
        notes_filtered = {}
        for note in notes:
            if tag in notes[note]["etiquetas"]:
                notes_filtered[note] = notes[note]
        button_tag_search.setText("Restablecer búsqueda")
        list_notes.clear()
        list_tags.clear()
        list_notes.addItems(list(notes_filtered.keys()))
    elif button_tag_search.text() == "Restablecer búsqueda":
        field_tag.clear()
        list_notes.clear()
        list_tags.clear()
        list_notes.addItems(list(notes.keys()))
        button_tag_search.setText("Buscar notas por etiqueta")
    else:
        pass

# Adjuntando el manejo de eventos
button_note_create.clicked.connect(add_note)
list_notes.itemClicked.connect(show_note)
button_note_save.clicked.connect(save_note)
button_note_del.clicked.connect(del_note)
button_tag_add.clicked.connect(add_tag)
button_tag_del.clicked.connect(del_tag)
button_tag_search.clicked.connect(search_tag)

# app startup 
list_notes.addItems(list(notes.keys()))
notes_win.show()
app.exec_()
