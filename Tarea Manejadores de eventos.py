import tkinter as tk
from tkinter import messagebox, scrolledtext
import json
from typing import List, Dict


class TaskManager:
    def __init__(self, root):
        self.root = root
        self.root.title("Gestor de Tareas - Ctrl + Q para salir")
        self.root.geometry("600x500")
        self.root.resizable(True, True)

        # Lista de tareas: cada tarea es un dict con 'text' y 'completed'
        self.tasks: List[Dict] = []
        self.selected_index = -1

        # Configurar atajos de teclado
        self.setup_keyboard_shortcuts()

        # Crear interfaz
        self.create_widgets()

        # Cargar tareas guardadas
        self.load_tasks()

    def setup_keyboard_shortcuts(self):
        """Configura todos los atajos de teclado"""
        self.root.bind('<Return>', self.add_task_from_entry)  # Enter para añadir
        self.root.bind('<c>', self.mark_completed)  # C para completar
        self.root.bind('<Delete>', self.delete_task)  # Delete para eliminar
        self.root.bind('<d>', self.delete_task)  # D para eliminar
        self.root.bind('<Escape>', self.on_escape)  # Escape para salir
        self.root.bind('<Control-q>', self.on_escape)  # Ctrl+Q para salir
        self.root.bind('<Up>', self.move_selection_up)  # Flecha arriba
        self.root.bind('<Down>', self.move_selection_down)  # Flecha abajo

    def create_widgets(self):
        """Crea todos los widgets de la interfaz"""
        # Frame principal
        main_frame = tk.Frame(self.root, padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Título
        title_label = tk.Label(main_frame, text="📝 Gestor de Tareas",
                               font=('Arial', 16, 'bold'))
        title_label.pack(pady=(0, 10))

        # Frame para entrada de tareas
        input_frame = tk.Frame(main_frame)
        input_frame.pack(fill=tk.X, pady=(0, 10))

        tk.Label(input_frame, text="Nueva tarea:", font=('Arial', 10, 'bold')).pack(side=tk.LEFT)

        self.task_entry = tk.Entry(input_frame, font=('Arial', 11),
                                   relief=tk.FLAT, bd=2, width=40)
        self.task_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 5))
        self.task_entry.focus()  # Foco inicial en el campo de entrada

        # Botones
        button_frame = tk.Frame(input_frame)
        button_frame.pack(side=tk.RIGHT)

        self.add_button = tk.Button(button_frame, text="➕ Añadir",
                                    command=self.add_task,
                                    bg='#4CAF50', fg='white', font=('Arial', 9, 'bold'),
                                    relief=tk.FLAT, padx=10)
        self.add_button.pack(side=tk.LEFT, padx=(0, 5))

        self.complete_button = tk.Button(button_frame, text="✅ Completar",
                                         command=self.mark_completed,
                                         bg='#2196F3', fg='white', font=('Arial', 9, 'bold'),
                                         relief=tk.FLAT, padx=10)
        self.complete_button.pack(side=tk.LEFT, padx=(0, 5))

        self.delete_button = tk.Button(button_frame, text="🗑️ Eliminar",
                                       command=self.delete_task,
                                       bg='#f44336', fg='white', font=('Arial', 9, 'bold'),
                                       relief=tk.FLAT, padx=10)
        self.delete_button.pack(side=tk.LEFT)

        # Instrucciones de atajos
        shortcuts_label = tk.Label(main_frame,
                                   text="Atajos: ↵=Añadir | C=Completar | Del/D=Eliminar | ↑↓=Navegar | Esc/Ctrl+Q=Salir",
                                   font=('Arial', 9), fg='gray')
        shortcuts_label.pack(pady=(0, 10))

        # Frame para lista de tareas
        list_frame = tk.Frame(main_frame)
        list_frame.pack(fill=tk.BOTH, expand=True)

        # Lista de tareas con scrollbar
        self.task_listbox = tk.Listbox(list_frame, font=('Arial', 10),
                                       selectmode=tk.SINGLE, height=15)
        scrollbar = tk.Scrollbar(list_frame, orient=tk.VERTICAL)
        self.task_listbox.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.task_listbox.yview)

        self.task_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Vincular selección en la lista
        self.task_listbox.bind('<<ListboxSelect>>', self.on_task_select)

    def add_task_from_entry(self, event=None):
        """Añade tarea desde el evento Enter"""
        self.add_task()

    def add_task(self):
        """Añade una nueva tarea"""
        task_text = self.task_entry.get().strip()
        if task_text:
            self.tasks.append({'text': task_text, 'completed': False})
            self.update_task_list()
            self.task_entry.delete(0, tk.END)
            self.task_entry.focus()
        else:
            messagebox.showwarning("Advertencia", "Por favor, ingresa una tarea.")

    def mark_completed(self, event=None):
        """Marca la tarea seleccionada como completada"""
        if self.selected_index >= 0 and self.selected_index < len(self.tasks):
            self.tasks[self.selected_index]['completed'] = not self.tasks[self.selected_index]['completed']
            self.update_task_list()

    def delete_task(self, event=None):
        """Elimina la tarea seleccionada"""
        if self.selected_index >= 0 and self.selected_index < len(self.tasks):
            del self.tasks[self.selected_index]
            self.selected_index = -1
            self.update_task_list()

    def on_task_select(self, event):
        """Maneja la selección de una tarea en la lista"""
        selection = self.task_listbox.curselection()
        if selection:
            self.selected_index = selection[0]

    def move_selection_up(self, event):
        """Mueve la selección hacia arriba"""
        if self.selected_index > 0:
            self.selected_index -= 1
            self.task_listbox.selection_clear(0, tk.END)
            self.task_listbox.selection_set(self.selected_index)
            self.task_listbox.see(self.selected_index)

    def move_selection_down(self, event):
        """Mueve la selección hacia abajo"""
        if self.selected_index < len(self.tasks) - 1:
            self.selected_index += 1
            self.task_listbox.selection_clear(0, tk.END)
            self.task_listbox.selection_set(self.selected_index)
            self.task_listbox.see(self.selected_index)

    def update_task_list(self):
        """Actualiza la visualización de la lista de tareas"""
        self.task_listbox.delete(0, tk.END)
        for i, task in enumerate(self.tasks):
            status = "✅" if task['completed'] else "⏳"
            display_text = f"{status} {task['text']}"
            if task['completed']:
                display_text = f"\u0336{display_text}\u0336"  # Línea tachada
            self.task_listbox.insert(tk.END, display_text)

        # Mantener selección si es válida
        if 0 <= self.selected_index < len(self.tasks):
            self.task_listbox.selection_set(self.selected_index)
            self.task_listbox.see(self.selected_index)

    def on_escape(self, event=None):
        """Cierra la aplicación"""
        self.save_tasks()
        self.root.quit()

    def save_tasks(self):
        """Guarda las tareas en un archivo JSON"""
        try:
            with open('tasks.json', 'w', encoding='utf-8') as f:
                json.dump(self.tasks, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Error guardando tareas: {e}")

    def load_tasks(self):
        """Carga las tareas desde el archivo JSON"""
        try:
            with open('tasks.json', 'r', encoding='utf-8') as f:
                self.tasks = json.load(f)
            self.update_task_list()
        except FileNotFoundError:
            self.tasks = []
        except Exception as e:
            print(f"Error cargando tareas: {e}")
            self.tasks = []


def main():
    root = tk.Tk()
    app = TaskManager(root)
    root.mainloop()


if __name__ == "__main__":
    main()