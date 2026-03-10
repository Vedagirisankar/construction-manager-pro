"""
Construction Manager Pro
Main UI Application using Tkinter (built-in Python)
Responsive, modern dark theme design
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, date
import threading
import os
import sys

# Local imports
import database as db
import export_utils as exp

# ══════════════════════════════════════════════════════════════════════════════
#  THEME & CONSTANTS
# ══════════════════════════════════════════════════════════════════════════════

# Color Palette - Deep Navy + Orange Construction Theme
C = {
    'bg':         '#0d1b2a',   # Dark navy background
    'bg2':        '#1a2f46',   # Slightly lighter panel
    'bg3':        '#243b55',   # Card/frame background
    'accent':     '#e8622a',   # Construction orange
    'accent2':    '#f49b2e',   # Amber
    'text':       '#e8edf2',   # Light text
    'text2':      '#9eb3c8',   # Muted text
    'success':    '#4caf7d',   # Green
    'danger':     '#e05252',   # Red
    'border':     '#2d4a66',   # Border color
    'input_bg':   '#162235',   # Input background
    'hover':      '#2a4a6b',   # Hover state
    'white':      '#ffffff',
    'separator':  '#1e3654',
    'tbl_head':   '#1a3c5e',   # Table header
    'tbl_even':   '#162235',   # Table even row
    'tbl_odd':    '#0d1b2a',   # Table odd row
    'tbl_sel':    '#2d5a8e',   # Selected row
}

FONTS = {
    'h1':    ('Segoe UI', 22, 'bold'),
    'h2':    ('Segoe UI', 16, 'bold'),
    'h3':    ('Segoe UI', 13, 'bold'),
    'body':  ('Segoe UI', 10),
    'small': ('Segoe UI', 9),
    'btn':   ('Segoe UI', 10, 'bold'),
    'mono':  ('Consolas', 10),
    'label': ('Segoe UI', 10, 'bold'),
}

ROLES = ['Mason', 'Driver', 'Barbender', 'Plant Operator','JCB Operator','AJAX Operator','Electrician', 'Plumber', 'Painter',
         'Helper', 'Supervisor', 'Engineer', 'Welder', 'Operator', 'Other']


# ══════════════════════════════════════════════════════════════════════════════
#  REUSABLE WIDGETS
# ══════════════════════════════════════════════════════════════════════════════

class StyledButton(tk.Button):
    def __init__(self, parent, text, command=None, style='primary', **kwargs):
        colors_map = {
            'primary': (C['accent'], C['white']),
            'secondary': (C['bg3'], C['text']),
            'success': (C['success'], C['white']),
            'danger': (C['danger'], C['white']),
            'accent2': (C['accent2'], C['bg']),
            'flat': (C['bg2'], C['text2']),
        }
        bg, fg = colors_map.get(style, colors_map['primary'])
        super().__init__(parent, text=text, command=command,
                         bg=bg, fg=fg, font=FONTS['btn'],
                         relief='flat', cursor='hand2',
                         padx=16, pady=8, bd=0,
                         activebackground=C['hover'], activeforeground=C['white'],
                         **kwargs)
        self._bg = bg
        self.bind('<Enter>', lambda e: self.config(bg=C['hover']))
        self.bind('<Leave>', lambda e: self.config(bg=self._bg))


class StyledEntry(tk.Entry):
    def __init__(self, parent, placeholder='', **kwargs):
        super().__init__(parent, bg=C['input_bg'], fg=C['text'],
                         insertbackground=C['text'], relief='flat',
                         font=FONTS['body'], bd=0,
                         highlightthickness=1,
                         highlightbackground=C['border'],
                         highlightcolor=C['accent'],
                         **kwargs)
        self._placeholder = placeholder
        self._has_placeholder = False
        if placeholder:
            self._show_placeholder()
        self.bind('<FocusIn>', self._on_focus_in)
        self.bind('<FocusOut>', self._on_focus_out)

    def _show_placeholder(self):
        self.insert(0, self._placeholder)
        self.config(fg=C['text2'])
        self._has_placeholder = True

    def _on_focus_in(self, e):
        if self._has_placeholder:
            self.delete(0, 'end')
            self.config(fg=C['text'])
            self._has_placeholder = False

    def _on_focus_out(self, e):
        if not self.get():
            self._show_placeholder()

    def get_value(self):
        if self._has_placeholder:
            return ''
        return self.get()


class StyledCombo(ttk.Combobox):
    def __init__(self, parent, values=None, **kwargs):
        super().__init__(parent, values=values or [], **kwargs)
        self.configure(font=FONTS['body'])


class Card(tk.Frame):
    def __init__(self, parent, title='', **kwargs):
        super().__init__(parent, bg=C['bg3'], relief='flat',
                         highlightbackground=C['border'],
                         highlightthickness=1, **kwargs)
        if title:
            tk.Label(self, text=title, font=FONTS['h3'],
                     bg=C['bg3'], fg=C['accent2']).pack(
                     anchor='w', padx=15, pady=(12, 5))
            tk.Frame(self, bg=C['border'], height=1).pack(
                     fill='x', padx=15, pady=(0, 10))


class ScrollableFrame(tk.Frame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        canvas = tk.Canvas(self, bg=C['bg2'], highlightthickness=0)
        scrollbar = tk.Scrollbar(self, orient='vertical', command=canvas.yview)
        self.inner = tk.Frame(canvas, bg=C['bg2'])
        self.inner.bind('<Configure>',
                        lambda e: canvas.configure(scrollregion=canvas.bbox('all')))
        canvas.create_window((0, 0), window=self.inner, anchor='nw')
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        canvas.bind_all('<MouseWheel>',
                        lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), 'units'))


class StyledTable(tk.Frame):
    """Treeview-based styled table"""
    def __init__(self, parent, columns, show_index=True, **kwargs):
        super().__init__(parent, bg=C['bg2'], **kwargs)
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Custom.Treeview',
                        background=C['tbl_odd'], foreground=C['text'],
                        fieldbackground=C['tbl_odd'], rowheight=28,
                        font=FONTS['body'])
        style.configure('Custom.Treeview.Heading',
                        background=C['tbl_head'], foreground=C['white'],
                        font=FONTS['label'], relief='flat')
        style.map('Custom.Treeview',
                  background=[('selected', C['tbl_sel'])],
                  foreground=[('selected', C['white'])])
        style.layout('Custom.Treeview', [
            ('Custom.Treeview.treearea', {'sticky': 'nswe'})
        ])

        self.tree = ttk.Treeview(self, columns=columns, show='headings',
                                  style='Custom.Treeview')
        vsb = tk.Scrollbar(self, orient='vertical', command=self.tree.yview,
                           bg=C['bg3'], troughcolor=C['bg2'])
        hsb = tk.Scrollbar(self, orient='horizontal', command=self.tree.xview,
                           bg=C['bg3'], troughcolor=C['bg2'])
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        self.tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)

        # Alternating row colors
        self.tree.tag_configure('even', background=C['tbl_even'])
        self.tree.tag_configure('odd', background=C['tbl_odd'])

    def set_columns(self, cols_config):
        """cols_config: list of (col_id, header, width)"""
        for col_id, header, width in cols_config:
            self.tree.heading(col_id, text=header)
            self.tree.column(col_id, width=width, anchor='center')

    def clear(self):
        self.tree.delete(*self.tree.get_children())

    def insert(self, values):
        count = len(self.tree.get_children())
        tag = 'even' if count % 2 == 0 else 'odd'
        self.tree.insert('', 'end', values=values, tags=(tag,))

    def get_selected(self):
        sel = self.tree.selection()
        if sel:
            return self.tree.item(sel[0])['values']
        return None


def label(parent, text, style='body', color=None, **kwargs):
    return tk.Label(parent, text=text, font=FONTS[style],
                    bg=parent['bg'], fg=color or C['text'], **kwargs)


def separator(parent, vertical=False):
    if vertical:
        return tk.Frame(parent, bg=C['separator'], width=1)
    return tk.Frame(parent, bg=C['separator'], height=1)


# ══════════════════════════════════════════════════════════════════════════════
#  DIALOGS
# ══════════════════════════════════════════════════════════════════════════════

class BaseDialog(tk.Toplevel):
    def __init__(self, parent, title, width=500, height=550):
        super().__init__(parent)
        self.title(title)
        self.configure(bg=C['bg'])
        self.resizable(False, False)
        # Center on parent
        parent.update_idletasks()
        px, py = parent.winfo_rootx(), parent.winfo_rooty()
        pw, ph = parent.winfo_width(), parent.winfo_height()
        x = px + (pw - width) // 2
        y = py + (ph - height) // 2
        self.geometry(f'{width}x{height}+{x}+{y}')
        self.grab_set()
        self.result = None

        # Title bar
        title_bar = tk.Frame(self, bg=C['accent'], height=50)
        title_bar.pack(fill='x')
        title_bar.pack_propagate(False)
        tk.Label(title_bar, text=title, font=FONTS['h3'],
                 bg=C['accent'], fg=C['white']).pack(side='left', padx=20, pady=12)

        self.content = tk.Frame(self, bg=C['bg'], padx=20, pady=15)
        self.content.pack(fill='both', expand=True)

    def field(self, parent, label_text, row, widget_factory=None):
        tk.Label(parent, text=label_text, font=FONTS['label'],
                 bg=C['bg'], fg=C['text2']).grid(row=row, column=0, sticky='w', pady=4)
        if widget_factory:
            w = widget_factory()
            w.grid(row=row, column=1, sticky='ew', pady=4, padx=(10, 0))
            return w


class AddEmployeeDialog(BaseDialog):
    def __init__(self, parent, employee=None):
        super().__init__(parent, 'Add Employee' if not employee else 'Edit Employee',
                         width=480, height=530)
        self.employee = employee
        c = self.content
        c.columnconfigure(1, weight=1)

        # Fields
        fields_frame = tk.Frame(c, bg=C['bg'])
        fields_frame.pack(fill='both', expand=True)
        fields_frame.columnconfigure(1, weight=1)

        self.name_var = tk.StringVar()
        self.role_var = tk.StringVar()
        self.phone_var = tk.StringVar()
        self.address_var = tk.StringVar()
        self.wage_var = tk.StringVar()
        self.date_var = tk.StringVar(value=datetime.now().strftime('%Y-%m-%d'))

        def make_entry(var, placeholder=''):
            e = tk.Entry(fields_frame, textvariable=var, bg=C['input_bg'], fg=C['text'],
                         insertbackground=C['text'], relief='flat', font=FONTS['body'],
                         highlightthickness=1, highlightbackground=C['border'],
                         highlightcolor=C['accent'])
            return e

        rows = [
            ('Name *', make_entry(self.name_var)),
            ('Role *', None),  # Combobox
            ('Phone', make_entry(self.phone_var)),
            ('Address', make_entry(self.address_var)),
            ('Daily Wage (Rs.)', make_entry(self.wage_var)),
            ('Joining Date', make_entry(self.date_var)),
        ]

        for i, (lbl, widget) in enumerate(rows):
            tk.Label(fields_frame, text=lbl, font=FONTS['label'],
                     bg=C['bg'], fg=C['text2']).grid(row=i, column=0, sticky='w', pady=6, padx=(0, 10))
            if lbl == 'Role *':
                widget = ttk.Combobox(fields_frame, textvariable=self.role_var,
                                      values=ROLES, font=FONTS['body'], state='readonly')
                self.role_var.set(ROLES[0])
            if widget:
                widget.grid(row=i, column=1, sticky='ew', pady=6)

        if employee:
            self.name_var.set(employee['name'])
            self.role_var.set(employee['role'])
            self.phone_var.set(employee.get('phone', ''))
            self.address_var.set(employee.get('address', ''))
            self.wage_var.set(str(employee.get('daily_wage', 0)))
            self.date_var.set(employee.get('joining_date', ''))

        # Buttons
        btn_frame = tk.Frame(c, bg=C['bg'])
        btn_frame.pack(fill='x', pady=(15, 0))
        StyledButton(btn_frame, 'Cancel', self.destroy, style='flat').pack(side='right', padx=(5, 0))
        StyledButton(btn_frame, 'Save Employee', self._save, style='primary').pack(side='right')

    def _save(self):
        name = self.name_var.get().strip()
        role = self.role_var.get()
        if not name:
            messagebox.showerror('Error', 'Name is required!', parent=self)
            return
        try:
            wage = float(self.wage_var.get() or 0)
        except ValueError:
            messagebox.showerror('Error', 'Daily wage must be a number!', parent=self)
            return

        self.result = {
            'name': name, 'role': role,
            'phone': self.phone_var.get(),
            'address': self.address_var.get(),
            'daily_wage': wage,
            'joining_date': self.date_var.get()
        }
        self.destroy()


class AddAttendanceDialog(BaseDialog):
    def __init__(self, parent, employee_id, employee_name):
        super().__init__(parent, f'Add Attendance - {employee_name}', width=420, height=360)
        self.employee_id = employee_id
        c = self.content
        c.columnconfigure(1, weight=1)

        self.date_var = tk.StringVar(value=datetime.now().strftime('%Y-%m-%d'))
        self.status_var = tk.StringVar(value='present')
        self.notes_var = tk.StringVar()

        fields_frame = tk.Frame(c, bg=C['bg'])
        fields_frame.pack(fill='both', expand=True)
        fields_frame.columnconfigure(1, weight=1)

        # Date
        tk.Label(fields_frame, text='Date', font=FONTS['label'], bg=C['bg'], fg=C['text2']).grid(row=0, column=0, sticky='w', pady=8)
        tk.Entry(fields_frame, textvariable=self.date_var, bg=C['input_bg'], fg=C['text'],
                 insertbackground=C['text'], relief='flat', font=FONTS['body'],
                 highlightthickness=1, highlightbackground=C['border'],
                 highlightcolor=C['accent']).grid(row=0, column=1, sticky='ew', pady=8, padx=(10,0))

        # Status
        tk.Label(fields_frame, text='Status', font=FONTS['label'], bg=C['bg'], fg=C['text2']).grid(row=1, column=0, sticky='w', pady=8)
        status_combo = ttk.Combobox(fields_frame, textvariable=self.status_var,
                                    values=['present', 'absent', 'half_day', 'holiday'],
                                    state='readonly', font=FONTS['body'])
        status_combo.grid(row=1, column=1, sticky='ew', pady=8, padx=(10,0))

        # Notes
        tk.Label(fields_frame, text='Notes', font=FONTS['label'], bg=C['bg'], fg=C['text2']).grid(row=2, column=0, sticky='w', pady=8)
        tk.Entry(fields_frame, textvariable=self.notes_var, bg=C['input_bg'], fg=C['text'],
                 insertbackground=C['text'], relief='flat', font=FONTS['body'],
                 highlightthickness=1, highlightbackground=C['border'],
                 highlightcolor=C['accent']).grid(row=2, column=1, sticky='ew', pady=8, padx=(10,0))

        btn_frame = tk.Frame(c, bg=C['bg'])
        btn_frame.pack(fill='x', pady=15)
        StyledButton(btn_frame, 'Cancel', self.destroy, style='flat').pack(side='right', padx=(5,0))
        StyledButton(btn_frame, 'Save', self._save, style='primary').pack(side='right')

    def _save(self):
        date_val = self.date_var.get().strip()
        if not date_val:
            messagebox.showerror('Error', 'Date is required!', parent=self)
            return
        db.add_attendance(self.employee_id, date_val, self.status_var.get(), self.notes_var.get())
        messagebox.showinfo('Success', 'Attendance saved!', parent=self)
        self.result = True
        self.destroy()


class AddFuelDialog(BaseDialog):
    def __init__(self, parent, employee_id, employee_name):
        super().__init__(parent, f'Add Fuel Log - {employee_name}', width=420, height=430)
        self.employee_id = employee_id
        c = self.content
        c.columnconfigure(1, weight=1)

        self.date_var = tk.StringVar(value=datetime.now().strftime('%Y-%m-%d'))
        self.vehicle_var = tk.StringVar()
        self.liters_var = tk.StringVar()
        self.amount_var = tk.StringVar()
        self.notes_var = tk.StringVar()

        fields_frame = tk.Frame(c, bg=C['bg'])
        fields_frame.pack(fill='both', expand=True)
        fields_frame.columnconfigure(1, weight=1)

        def make_entry(var):
            return tk.Entry(fields_frame, textvariable=var, bg=C['input_bg'], fg=C['text'],
                            insertbackground=C['text'], relief='flat', font=FONTS['body'],
                            highlightthickness=1, highlightbackground=C['border'],
                            highlightcolor=C['accent'])

        for row, (lbl, var) in enumerate([
            ('Date', self.date_var), ('Vehicle No.', self.vehicle_var),
            ('Liters (L)', self.liters_var), ('Amount (Rs.)', self.amount_var),
            ('Notes', self.notes_var)
        ]):
            tk.Label(fields_frame, text=lbl, font=FONTS['label'],
                     bg=C['bg'], fg=C['text2']).grid(row=row, column=0, sticky='w', pady=7)
            make_entry(var).grid(row=row, column=1, sticky='ew', pady=7, padx=(10,0))

        btn_frame = tk.Frame(c, bg=C['bg'])
        btn_frame.pack(fill='x', pady=15)
        StyledButton(btn_frame, 'Cancel', self.destroy, style='flat').pack(side='right', padx=(5,0))
        StyledButton(btn_frame, 'Save', self._save, style='primary').pack(side='right')

    def _save(self):
        try:
            liters = float(self.liters_var.get() or 0)
            amount = float(self.amount_var.get() or 0)
        except ValueError:
            messagebox.showerror('Error', 'Liters and Amount must be numbers!', parent=self)
            return
        db.add_fuel_log(self.employee_id, self.date_var.get(),
                        self.vehicle_var.get(), liters, amount, self.notes_var.get())
        messagebox.showinfo('Success', 'Fuel log saved!', parent=self)
        self.result = True
        self.destroy()


class AddMaterialDialog(BaseDialog):
    def __init__(self, parent, material=None):
        super().__init__(parent, 'Add Material Entry', width=480, height=580)
        c = self.content
        c.columnconfigure(1, weight=1)

        self.date_var = tk.StringVar(value=datetime.now().strftime('%Y-%m-%d'))
        self.mat_var = tk.StringVar()
        self.load_var = tk.StringVar()
        self.empty_var = tk.StringVar()
        self.net_var = tk.StringVar()
        self.supplier_var = tk.StringVar()
        self.vehicle_var = tk.StringVar()
        self.rate_var = tk.StringVar()
        self.notes_var = tk.StringVar()

        fields_frame = tk.Frame(c, bg=C['bg'])
        fields_frame.pack(fill='both', expand=True)
        fields_frame.columnconfigure(1, weight=1)

        def make_entry(var):
            return tk.Entry(fields_frame, textvariable=var, bg=C['input_bg'], fg=C['text'],
                            insertbackground=C['text'], relief='flat', font=FONTS['body'],
                            highlightthickness=1, highlightbackground=C['border'],
                            highlightcolor=C['accent'])

        field_list = [
            ('Date *', self.date_var), ('Material Name *', self.mat_var),
            ('Load Weight', self.load_var), ('Empty Weight', self.empty_var),
            ('Net Weight', self.net_var), ('Supplier', self.supplier_var),
            ('Vehicle No.', self.vehicle_var), ('Rate (Rs./unit)', self.rate_var),
            ('Notes', self.notes_var),
        ]

        for row, (lbl, var) in enumerate(field_list):
            tk.Label(fields_frame, text=lbl, font=FONTS['label'],
                     bg=C['bg'], fg=C['text2']).grid(row=row, column=0, sticky='w', pady=5)
            e = make_entry(var)
            e.grid(row=row, column=1, sticky='ew', pady=5, padx=(10,0))

        # Auto-calculate net weight
        def calc_net(*args):
            try:
                net = float(self.load_var.get() or 0) - float(self.empty_var.get() or 0)
                self.net_var.set(f'{net:.2f}')
                # Calc amount
                rate = float(self.rate_var.get() or 0)
                self.amount = net * rate
            except:
                pass
        self.load_var.trace('w', calc_net)
        self.empty_var.trace('w', calc_net)
        self.rate_var.trace('w', calc_net)

        btn_frame = tk.Frame(c, bg=C['bg'])
        btn_frame.pack(fill='x', pady=10)
        StyledButton(btn_frame, 'Cancel', self.destroy, style='flat').pack(side='right', padx=(5,0))
        StyledButton(btn_frame, 'Save Material', self._save, style='primary').pack(side='right')
        self.amount = 0

    def _save(self):
        if not self.mat_var.get().strip() or not self.date_var.get().strip():
            messagebox.showerror('Error', 'Date and Material Name are required!', parent=self)
            return
        try:
            load = float(self.load_var.get() or 0)
            empty = float(self.empty_var.get() or 0)
            net = float(self.net_var.get() or 0)
            rate = float(self.rate_var.get() or 0)
            amount = net * rate
        except ValueError:
            messagebox.showerror('Error', 'Weight and rate must be numbers!', parent=self)
            return
        db.add_material(self.date_var.get(), self.mat_var.get(), load, empty, net,
                        self.supplier_var.get(), self.vehicle_var.get(), rate, amount, self.notes_var.get())
        messagebox.showinfo('Success', 'Material entry saved!', parent=self)
        self.result = True
        self.destroy()


class GSTBillDialog(BaseDialog):
    def __init__(self, parent):
        super().__init__(parent, 'Create GST Bill', width=700, height=680)
        self.geometry('700x680')
        self.resizable(True, True)
        c = self.content
        c.columnconfigure(0, weight=1)
        c.columnconfigure(1, weight=1)

        self.client_name_var = tk.StringVar()
        self.client_addr_var = tk.StringVar()
        self.client_gstin_var = tk.StringVar()
        self.date_var = tk.StringVar(value=datetime.now().strftime('%Y-%m-%d'))
        self.cgst_var = tk.StringVar(value='9')
        self.sgst_var = tk.StringVar(value='9')
        self.notes_var = tk.StringVar()
        self.items = []

        def make_entry(parent_frame, var, col, col2=1):
            return tk.Entry(parent_frame, textvariable=var, bg=C['input_bg'], fg=C['text'],
                            insertbackground=C['text'], relief='flat', font=FONTS['body'],
                            highlightthickness=1, highlightbackground=C['border'],
                            highlightcolor=C['accent'])

        # Client info
        info_frame = tk.Frame(c, bg=C['bg'])
        info_frame.grid(row=0, column=0, columnspan=2, sticky='ew', pady=(0,10))
        info_frame.columnconfigure(1, weight=1)
        info_frame.columnconfigure(3, weight=1)

        tk.Label(info_frame, text='Client Name *', font=FONTS['label'], bg=C['bg'], fg=C['text2']).grid(row=0, column=0, sticky='w', pady=5, padx=(0,8))
        tk.Entry(info_frame, textvariable=self.client_name_var, bg=C['input_bg'], fg=C['text'],
                 insertbackground=C['text'], relief='flat', font=FONTS['body'],
                 highlightthickness=1, highlightbackground=C['border'],
                 highlightcolor=C['accent']).grid(row=0, column=1, sticky='ew', pady=5, padx=(0,20))

        tk.Label(info_frame, text='Bill Date', font=FONTS['label'], bg=C['bg'], fg=C['text2']).grid(row=0, column=2, sticky='w', pady=5, padx=(0,8))
        tk.Entry(info_frame, textvariable=self.date_var, bg=C['input_bg'], fg=C['text'],
                 insertbackground=C['text'], relief='flat', font=FONTS['body'],
                 highlightthickness=1, highlightbackground=C['border'],
                 highlightcolor=C['accent'], width=15).grid(row=0, column=3, sticky='ew', pady=5)

        tk.Label(info_frame, text='Address', font=FONTS['label'], bg=C['bg'], fg=C['text2']).grid(row=1, column=0, sticky='w', pady=5, padx=(0,8))
        tk.Entry(info_frame, textvariable=self.client_addr_var, bg=C['input_bg'], fg=C['text'],
                 insertbackground=C['text'], relief='flat', font=FONTS['body'],
                 highlightthickness=1, highlightbackground=C['border'],
                 highlightcolor=C['accent']).grid(row=1, column=1, sticky='ew', pady=5, padx=(0,20))

        tk.Label(info_frame, text='GSTIN', font=FONTS['label'], bg=C['bg'], fg=C['text2']).grid(row=1, column=2, sticky='w', pady=5, padx=(0,8))
        tk.Entry(info_frame, textvariable=self.client_gstin_var, bg=C['input_bg'], fg=C['text'],
                 insertbackground=C['text'], relief='flat', font=FONTS['body'],
                 highlightthickness=1, highlightbackground=C['border'],
                 highlightcolor=C['accent'], width=15).grid(row=1, column=3, sticky='ew', pady=5)

        separator(c).grid(row=1, column=0, columnspan=2, sticky='ew', pady=5)

        # Items section
        tk.Label(c, text='Bill Items', font=FONTS['h3'], bg=C['bg'], fg=C['accent2']).grid(row=2, column=0, sticky='w', pady=(5,3))

        # Items table
        items_outer = tk.Frame(c, bg=C['bg'])
        items_outer.grid(row=3, column=0, columnspan=2, sticky='nsew', pady=5)
        c.rowconfigure(3, weight=1)

        col_headers = ['Description', 'HSN', 'Qty', 'Unit', 'Rate (Rs.)', 'Amount (Rs.)', '']
        for col, h in enumerate(col_headers):
            tk.Label(items_outer, text=h, font=FONTS['label'], bg=C['tbl_head'], fg=C['white'],
                     padx=8, pady=5).grid(row=0, column=col, sticky='ew')
            items_outer.columnconfigure(col, weight=1 if col == 0 else 0)

        self.items_frame = tk.Frame(items_outer, bg=C['bg'])
        self.items_frame.grid(row=1, column=0, columnspan=7, sticky='ew')
        for col in range(7):
            self.items_frame.columnconfigure(col, weight=1 if col == 0 else 0)

        StyledButton(items_outer, '+ Add Item', self._add_item_row, style='secondary').grid(
            row=2, column=0, sticky='w', pady=5)

        # Tax rates + total
        tax_frame = tk.Frame(c, bg=C['bg'])
        tax_frame.grid(row=4, column=0, columnspan=2, sticky='ew', pady=5)

        tk.Label(tax_frame, text='CGST %', font=FONTS['label'], bg=C['bg'], fg=C['text2']).grid(row=0, column=0, sticky='w', padx=(0,5))
        tk.Entry(tax_frame, textvariable=self.cgst_var, bg=C['input_bg'], fg=C['text'],
                 insertbackground=C['text'], relief='flat', font=FONTS['body'],
                 highlightthickness=1, highlightbackground=C['border'], width=6).grid(row=0, column=1, padx=(0,20))

        tk.Label(tax_frame, text='SGST %', font=FONTS['label'], bg=C['bg'], fg=C['text2']).grid(row=0, column=2, sticky='w', padx=(0,5))
        tk.Entry(tax_frame, textvariable=self.sgst_var, bg=C['input_bg'], fg=C['text'],
                 insertbackground=C['text'], relief='flat', font=FONTS['body'],
                 highlightthickness=1, highlightbackground=C['border'], width=6).grid(row=0, column=3)

        # Buttons
        btn_frame = tk.Frame(c, bg=C['bg'])
        btn_frame.grid(row=5, column=0, columnspan=2, sticky='ew', pady=10)
        StyledButton(btn_frame, 'Cancel', self.destroy, style='flat').pack(side='right', padx=(5,0))
        StyledButton(btn_frame, 'Create Bill', self._save, style='primary').pack(side='right')

        self.item_rows = []
        self._add_item_row()  # Start with one row

    def _add_item_row(self):
        row_num = len(self.item_rows)
        row_frame = tk.Frame(self.items_frame, bg=C['bg'])
        row_frame.grid(row=row_num, column=0, columnspan=7, sticky='ew', pady=2)

        def ent(width=None, **kw):
            e = tk.Entry(row_frame, bg=C['input_bg'], fg=C['text'],
                         insertbackground=C['text'], relief='flat', font=FONTS['body'],
                         highlightthickness=1, highlightbackground=C['border'],
                         highlightcolor=C['accent'], **kw)
            if width:
                e.config(width=width)
            return e

        desc = ent()
        desc.pack(side='left', fill='x', expand=True, padx=2)
        hsn = ent(width=8)
        hsn.pack(side='left', padx=2)
        qty = ent(width=6)
        qty.pack(side='left', padx=2)
        unit = ent(width=6)
        unit.pack(side='left', padx=2)
        rate = ent(width=9)
        rate.pack(side='left', padx=2)
        amt_var = tk.StringVar(value='0')
        amt_lbl = tk.Label(row_frame, textvariable=amt_var, bg=C['input_bg'],
                           fg=C['accent2'], font=FONTS['body'], width=12, anchor='e', padx=5)
        amt_lbl.pack(side='left', padx=2)

        def calc_amount(*args):
            try:
                a = float(qty.get() or 1) * float(rate.get() or 0)
                amt_var.set(f'Rs.{a:.2f}')
            except: pass
        qty.bind('<KeyRelease>', calc_amount)
        rate.bind('<KeyRelease>', calc_amount)

        def remove_row():
            self.item_rows.remove(row_data)
            row_frame.destroy()

        tk.Button(row_frame, text='✕', command=remove_row, bg=C['danger'], fg='white',
                  relief='flat', cursor='hand2', font=FONTS['small'], padx=4).pack(side='left', padx=2)

        row_data = {'frame': row_frame, 'desc': desc, 'hsn': hsn, 'qty': qty,
                    'unit': unit, 'rate': rate, 'amt_var': amt_var}
        self.item_rows.append(row_data)

    def _save(self):
        if not self.client_name_var.get().strip():
            messagebox.showerror('Error', 'Client name is required!', parent=self)
            return
        items = []
        for row in self.item_rows:
            desc = row['desc'].get().strip()
            if not desc:
                continue
            try:
                qty = float(row['qty'].get() or 1)
                rate = float(row['rate'].get() or 0)
            except ValueError:
                messagebox.showerror('Error', f'Invalid quantity/rate for item: {desc}', parent=self)
                return
            items.append({
                'description': desc,
                'hsn_code': row['hsn'].get(),
                'quantity': qty,
                'unit': row['unit'].get() or 'Nos',
                'rate': rate,
                'amount': qty * rate
            })
        if not items:
            messagebox.showerror('Error', 'Add at least one item!', parent=self)
            return
        try:
            cgst = float(self.cgst_var.get() or 9)
            sgst = float(self.sgst_var.get() or 9)
        except ValueError:
            cgst, sgst = 9, 9

        bill_no = db.add_gst_bill(
            self.date_var.get(), self.client_name_var.get(),
            self.client_addr_var.get(), self.client_gstin_var.get(),
            items, cgst, sgst, self.notes_var.get()
        )
        messagebox.showinfo('Success', f'Bill {bill_no} created successfully!', parent=self)
        self.result = bill_no
        self.destroy()


# ══════════════════════════════════════════════════════════════════════════════
#  MAIN PAGES
# ══════════════════════════════════════════════════════════════════════════════

class EmployeesPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=C['bg2'])
        self.app = app
        self._build()

    def _build(self):
        # Top bar
        top = tk.Frame(self, bg=C['bg2'])
        top.pack(fill='x', padx=20, pady=15)
        tk.Label(top, text='👷 Employees', font=FONTS['h2'],
                 bg=C['bg2'], fg=C['text']).pack(side='left')

        btn_frame = tk.Frame(top, bg=C['bg2'])
        btn_frame.pack(side='right')
        StyledButton(btn_frame, '+ Add Employee', self._add_employee, style='primary').pack(side='left', padx=5)

        separator(self).pack(fill='x', padx=20)

        # Search bar
        search_frame = tk.Frame(self, bg=C['bg2'])
        search_frame.pack(fill='x', padx=20, pady=10)
        tk.Label(search_frame, text='🔍 Search:', font=FONTS['body'],
                 bg=C['bg2'], fg=C['text2']).pack(side='left')
        self.search_var = tk.StringVar()
        self.search_var.trace('w', lambda *a: self._load_employees())
        tk.Entry(search_frame, textvariable=self.search_var, bg=C['input_bg'], fg=C['text'],
                 insertbackground=C['text'], relief='flat', font=FONTS['body'],
                 highlightthickness=1, highlightbackground=C['border'],
                 highlightcolor=C['accent'], width=30).pack(side='left', padx=10)

        # Split view
        split = tk.Frame(self, bg=C['bg2'])
        split.pack(fill='both', expand=True, padx=20, pady=5)
        split.columnconfigure(0, weight=2)
        split.columnconfigure(1, weight=0)
        split.columnconfigure(2, weight=3)
        split.rowconfigure(0, weight=1)

        # Employee list (left)
        left = tk.Frame(split, bg=C['bg3'], relief='flat',
                        highlightbackground=C['border'], highlightthickness=1)
        left.grid(row=0, column=0, sticky='nsew', padx=(0,5))
        tk.Label(left, text='Employee List', font=FONTS['label'],
                 bg=C['bg3'], fg=C['text2'], padx=15, pady=8).pack(anchor='w')
        separator(left).pack(fill='x')

        self.emp_listbox = tk.Listbox(left, bg=C['bg3'], fg=C['text'],
                                       selectbackground=C['accent'], selectforeground=C['white'],
                                       font=FONTS['body'], relief='flat', bd=0,
                                       activestyle='none', cursor='hand2')
        self.emp_listbox.pack(fill='both', expand=True, padx=5, pady=5)
        self.emp_listbox.bind('<<ListboxSelect>>', self._on_employee_select)

        # Vertical separator
        separator(split, vertical=True).grid(row=0, column=1, sticky='ns', padx=5)

        # Employee detail (right)
        right_outer = tk.Frame(split, bg=C['bg2'])
        right_outer.grid(row=0, column=2, sticky='nsew')
        self.detail_frame = tk.Frame(right_outer, bg=C['bg2'])
        self.detail_frame.pack(fill='both', expand=True)
        self._show_placeholder()

        self.employees = []
        self._load_employees()

    def _show_placeholder(self):
        for w in self.detail_frame.winfo_children():
            w.destroy()
        tk.Label(self.detail_frame, text='Select an employee\nto view details',
                 font=FONTS['h3'], bg=C['bg2'], fg=C['text2'],
                 justify='center').pack(expand=True)

    def _load_employees(self):
        self.employees = db.get_all_employees()
        search = self.search_var.get().lower()
        self.emp_listbox.delete(0, 'end')
        self._filtered = []
        for emp in self.employees:
            if search in emp['name'].lower() or search in emp['role'].lower():
                display = f"  {emp['name']}  [{emp['role']}]"
                self.emp_listbox.insert('end', display)
                self._filtered.append(emp)

    def _on_employee_select(self, event):
        sel = self.emp_listbox.curselection()
        if not sel:
            return
        emp = self._filtered[sel[0]]
        self._show_employee_detail(emp)

    def _show_employee_detail(self, emp):
        for w in self.detail_frame.winfo_children():
            w.destroy()

        # Scrollable detail view
        canvas = tk.Canvas(self.detail_frame, bg=C['bg2'], highlightthickness=0)
        vsb = tk.Scrollbar(self.detail_frame, orient='vertical', command=canvas.yview)
        inner = tk.Frame(canvas, bg=C['bg2'])
        inner.bind('<Configure>', lambda e: canvas.configure(scrollregion=canvas.bbox('all')))
        canvas.create_window((0,0), window=inner, anchor='nw')
        canvas.configure(yscrollcommand=vsb.set)
        canvas.pack(side='left', fill='both', expand=True)
        vsb.pack(side='right', fill='y')

        # Employee header card
        header = tk.Frame(inner, bg=C['bg3'], padx=15, pady=12,
                          highlightbackground=C['border'], highlightthickness=1)
        header.pack(fill='x', pady=(0,10))

        # Avatar circle
        avatar_frame = tk.Frame(header, bg=C['bg3'])
        avatar_frame.pack(side='left', padx=(0,15))
        role_icon = {'Driver': '🚛', 'Mason': '🧱', 'Carpenter': '🪚',
                     'Electrician': '⚡', 'Supervisor': '📋'}.get(emp['role'], '👷')
        tk.Label(avatar_frame, text=role_icon, font=('Segoe UI Emoji', 32),
                 bg=C['accent'], fg=C['white'], width=3, height=1,
                 padx=5, pady=5).pack()

        info = tk.Frame(header, bg=C['bg3'])
        info.pack(side='left', fill='x', expand=True)
        tk.Label(info, text=emp['name'], font=FONTS['h2'],
                 bg=C['bg3'], fg=C['text']).pack(anchor='w')
        tk.Label(info, text=f"{emp['role']}  •  Ph: {emp.get('phone','-')}  •  Rs.{emp.get('daily_wage',0)}/day",
                 font=FONTS['body'], bg=C['bg3'], fg=C['text2']).pack(anchor='w')
        tk.Label(info, text=f"Joined: {emp.get('joining_date','-')}",
                 font=FONTS['small'], bg=C['bg3'], fg=C['text2']).pack(anchor='w')

        action_frame = tk.Frame(header, bg=C['bg3'])
        action_frame.pack(side='right')
        StyledButton(action_frame, '✏️ Edit', lambda: self._edit_employee(emp), style='secondary').pack(pady=2)
        StyledButton(action_frame, '🗑 Delete', lambda: self._delete_employee(emp), style='danger').pack(pady=2)

        # Get data
        attendance = db.get_attendance(emp['id'])
        fuel_logs = db.get_fuel_logs(emp['id'])
        settings = db.get_settings()

        # Attendance summary card
        att_card = tk.Frame(inner, bg=C['bg3'], padx=15, pady=10,
                            highlightbackground=C['border'], highlightthickness=1)
        att_card.pack(fill='x', pady=(0,10))
        tk.Label(att_card, text='📅 Attendance Summary', font=FONTS['h3'],
                 bg=C['bg3'], fg=C['accent2']).pack(anchor='w', pady=(0,8))

        present = sum(1 for a in attendance if a['status'] == 'present')
        absent = sum(1 for a in attendance if a['status'] == 'absent')
        half = sum(1 for a in attendance if a['status'] == 'half_day')
        total_wage = (present + half * 0.5) * emp.get('daily_wage', 0)

        stats_frame = tk.Frame(att_card, bg=C['bg3'])
        stats_frame.pack(fill='x', pady=5)
        for label_text, value, color in [
            ('Total Days', len(attendance), C['text']),
            ('Present', present, C['success']),
            ('Absent', absent, C['danger']),
            ('Half Day', half, C['accent2']),
            ('Est. Wages', f'Rs.{total_wage:.0f}', C['accent']),
        ]:
            stat_box = tk.Frame(stats_frame, bg=C['tbl_head'], padx=12, pady=8)
            stat_box.pack(side='left', padx=5)
            tk.Label(stat_box, text=str(value), font=FONTS['h3'],
                     bg=C['tbl_head'], fg=color).pack()
            tk.Label(stat_box, text=label_text, font=FONTS['small'],
                     bg=C['tbl_head'], fg=C['text2']).pack()

        # Attendance buttons
        att_btn_frame = tk.Frame(att_card, bg=C['bg3'])
        att_btn_frame.pack(fill='x', pady=5)
        StyledButton(att_btn_frame, '+ Mark Attendance',
                     lambda: self._add_attendance(emp), style='success').pack(side='left', padx=(0,5))

        # Recent attendance table
        if attendance:
            att_tbl_frame = tk.Frame(att_card, bg=C['bg3'])
            att_tbl_frame.pack(fill='x', pady=5)
            cols = ('date', 'status', 'notes')
            tbl = StyledTable(att_tbl_frame, cols)
            tbl.set_columns([('date', 'Date', 130), ('status', 'Status', 120), ('notes', 'Notes', 250)])
            for a in attendance[:20]:
                tbl.insert((a['date'], a['status'].replace('_', ' ').title(), a.get('notes', '') or ''))
            tbl.pack(fill='x')

        # Fuel log (only for drivers or if logs exist)
        if emp['role'] == 'Driver' or fuel_logs:
            fuel_card = tk.Frame(inner, bg=C['bg3'], padx=15, pady=10,
                                 highlightbackground=C['border'], highlightthickness=1)
            fuel_card.pack(fill='x', pady=(0,10))
            tk.Label(fuel_card, text='⛽ Diesel / Fuel Log', font=FONTS['h3'],
                     bg=C['bg3'], fg=C['accent2']).pack(anchor='w', pady=(0,5))

            if fuel_logs:
                total_l = sum(f['liters'] for f in fuel_logs)
                total_a = sum(f['amount'] for f in fuel_logs)
                tk.Label(fuel_card, text=f"Total: {total_l:.2f} L  |  Rs.{total_a:.2f}",
                         font=FONTS['body'], bg=C['bg3'], fg=C['text2']).pack(anchor='w', pady=3)

            fuel_btn_frame = tk.Frame(fuel_card, bg=C['bg3'])
            fuel_btn_frame.pack(fill='x', pady=5)
            StyledButton(fuel_btn_frame, '+ Add Fuel Entry',
                         lambda: self._add_fuel(emp), style='secondary').pack(side='left')

            if fuel_logs:
                fcols = ('date', 'vehicle', 'liters', 'amount', 'notes')
                ftbl = StyledTable(fuel_card, fcols)
                ftbl.set_columns([('date', 'Date', 120), ('vehicle', 'Vehicle', 120),
                                   ('liters', 'Liters', 80), ('amount', 'Amount (Rs.)', 110), ('notes', 'Notes', 200)])
                for f in fuel_logs[:20]:
                    ftbl.insert((f['date'], f.get('vehicle','-'), f"{f['liters']:.2f}",
                                 f"Rs.{f['amount']:.2f}", f.get('notes','') or ''))
                ftbl.pack(fill='x', pady=5)

        # Export buttons
        exp_frame = tk.Frame(inner, bg=C['bg2'], pady=10)
        exp_frame.pack(fill='x')
        tk.Label(exp_frame, text='Export:', font=FONTS['label'],
                 bg=C['bg2'], fg=C['text2']).pack(side='left', padx=(0,10))
        StyledButton(exp_frame, '📄 Export PDF',
                     lambda: self._export_pdf(emp, attendance, fuel_logs, settings),
                     style='accent2').pack(side='left', padx=5)
        StyledButton(exp_frame, '📊 Export Excel',
                     lambda: self._export_excel(emp, attendance, fuel_logs, settings),
                     style='secondary').pack(side='left', padx=5)

    def _add_employee(self):
        dlg = AddEmployeeDialog(self.app)
        self.app.wait_window(dlg)
        if dlg.result:
            r = dlg.result
            db.add_employee(r['name'], r['role'], r['phone'], r['address'],
                            r['daily_wage'], r['joining_date'])
            self._load_employees()
            messagebox.showinfo('Success', f"Employee '{r['name']}' added!")

    def _edit_employee(self, emp):
        dlg = AddEmployeeDialog(self.app, emp)
        self.app.wait_window(dlg)
        if dlg.result:
            r = dlg.result
            db.update_employee(emp['id'], r['name'], r['role'], r['phone'],
                               r['address'], r['daily_wage'], r['joining_date'])
            self._load_employees()

    def _delete_employee(self, emp):
        if messagebox.askyesno('Confirm', f"Delete employee '{emp['name']}'?\nAll attendance and fuel logs will be deleted."):
            db.delete_employee(emp['id'])
            self._load_employees()
            self._show_placeholder()

    def _add_attendance(self, emp):
        dlg = AddAttendanceDialog(self.app, emp['id'], emp['name'])
        self.app.wait_window(dlg)
        if dlg.result:
            self._show_employee_detail(emp)

    def _add_fuel(self, emp):
        dlg = AddFuelDialog(self.app, emp['id'], emp['name'])
        self.app.wait_window(dlg)
        if dlg.result:
            self._show_employee_detail(emp)

    def _export_pdf(self, emp, attendance, fuel_logs, settings):
        path, err = exp.export_employee_pdf(emp, attendance, fuel_logs, settings)
        if err:
            messagebox.showerror('Export Error', f"Could not export PDF.\n{err}\n\nInstall with: pip install reportlab")
        else:
            messagebox.showinfo('PDF Exported', f"Saved to:\n{path}")
            if os.name == 'nt':
                os.startfile(path)

    def _export_excel(self, emp, attendance, fuel_logs, settings):
        path, err = exp.export_employee_excel(emp, attendance, fuel_logs, settings)
        if err:
            messagebox.showerror('Export Error', f"Could not export Excel.\n{err}\n\nInstall with: pip install openpyxl")
        else:
            messagebox.showinfo('Excel Exported', f"Saved to:\n{path}")
            if os.name == 'nt':
                os.startfile(path)


class MaterialsPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=C['bg2'])
        self.app = app
        self._build()

    def _build(self):
        top = tk.Frame(self, bg=C['bg2'])
        top.pack(fill='x', padx=20, pady=15)
        tk.Label(top, text='🧱 Material Register', font=FONTS['h2'],
                 bg=C['bg2'], fg=C['text']).pack(side='left')
        StyledButton(top, '+ Add Entry', self._add_material, style='primary').pack(side='right')

        separator(self).pack(fill='x', padx=20)

        # Filters
        filter_frame = tk.Frame(self, bg=C['bg2'])
        filter_frame.pack(fill='x', padx=20, pady=10)

        tk.Label(filter_frame, text='From:', font=FONTS['label'], bg=C['bg2'], fg=C['text2']).pack(side='left')
        self.from_var = tk.StringVar()
        tk.Entry(filter_frame, textvariable=self.from_var, bg=C['input_bg'], fg=C['text'],
                 insertbackground=C['text'], relief='flat', font=FONTS['body'],
                 highlightthickness=1, highlightbackground=C['border'],
                 highlightcolor=C['accent'], width=12).pack(side='left', padx=5)

        tk.Label(filter_frame, text='To:', font=FONTS['label'], bg=C['bg2'], fg=C['text2']).pack(side='left', padx=(10,0))
        self.to_var = tk.StringVar()
        tk.Entry(filter_frame, textvariable=self.to_var, bg=C['input_bg'], fg=C['text'],
                 insertbackground=C['text'], relief='flat', font=FONTS['body'],
                 highlightthickness=1, highlightbackground=C['border'],
                 highlightcolor=C['accent'], width=12).pack(side='left', padx=5)

        tk.Label(filter_frame, text='Material:', font=FONTS['label'], bg=C['bg2'], fg=C['text2']).pack(side='left', padx=(10,0))
        self.mat_search_var = tk.StringVar()
        tk.Entry(filter_frame, textvariable=self.mat_search_var, bg=C['input_bg'], fg=C['text'],
                 insertbackground=C['text'], relief='flat', font=FONTS['body'],
                 highlightthickness=1, highlightbackground=C['border'],
                 highlightcolor=C['accent'], width=15).pack(side='left', padx=5)

        StyledButton(filter_frame, '🔍 Filter', self._load_materials, style='secondary').pack(side='left', padx=5)
        StyledButton(filter_frame, '🔄 Reset', self._reset_filter, style='flat').pack(side='left')

        # Export buttons
        exp_frame = tk.Frame(filter_frame, bg=C['bg2'])
        exp_frame.pack(side='right')
        StyledButton(exp_frame, '📄 PDF', self._export_pdf, style='accent2').pack(side='left', padx=3)
        StyledButton(exp_frame, '📊 Excel', self._export_excel, style='secondary').pack(side='left', padx=3)

        separator(self).pack(fill='x', padx=20)

        # Summary bar
        self.summary_frame = tk.Frame(self, bg=C['bg3'])
        self.summary_frame.pack(fill='x', padx=20, pady=5)

        # Table
        tbl_frame = tk.Frame(self, bg=C['bg2'])
        tbl_frame.pack(fill='both', expand=True, padx=20, pady=5)

        cols = ('date', 'material', 'load', 'empty', 'net', 'supplier', 'vehicle', 'rate', 'amount')
        self.table = StyledTable(tbl_frame, cols)
        self.table.set_columns([
            ('date', 'Date', 100), ('material', 'Material', 150),
            ('load', 'Load Wt', 90), ('empty', 'Empty Wt', 90), ('net', 'Net Wt', 90),
            ('supplier', 'Supplier', 130), ('vehicle', 'Vehicle', 100),
            ('rate', 'Rate Rs.', 80), ('amount', 'Amount Rs.', 100)
        ])
        self.table.pack(fill='both', expand=True)
        self.table.tree.bind('<Double-Button-1>', self._on_double_click)

        self.materials = []
        self._load_materials()

    def _load_materials(self):
        self.materials = db.get_materials(
            self.from_var.get() or None,
            self.to_var.get() or None,
            self.mat_search_var.get() or None
        )
        self.table.clear()
        for m in self.materials:
            self.table.insert((
                m['date'], m['material_name'],
                f"{m.get('load_weight',0):.2f}", f"{m.get('empty_weight',0):.2f}",
                f"{m.get('net_weight',0):.2f}", m.get('supplier','-'),
                m.get('vehicle_no','-'), f"Rs.{m.get('rate',0):.2f}",
                f"Rs.{m.get('amount',0):.2f}"
            ))

        # Update summary
        for w in self.summary_frame.winfo_children():
            w.destroy()
        total_net = sum(m.get('net_weight', 0) for m in self.materials)
        total_amt = sum(m.get('amount', 0) for m in self.materials)
        for txt, val in [
            ('Records', len(self.materials)),
            ('Total Net Weight', f'{total_net:.2f}'),
            ('Total Amount', f'Rs.{total_amt:.2f}'),
        ]:
            box = tk.Frame(self.summary_frame, bg=C['tbl_head'], padx=20, pady=6)
            box.pack(side='left', padx=5, pady=5)
            tk.Label(box, text=str(val), font=FONTS['h3'],
                     bg=C['tbl_head'], fg=C['accent2']).pack()
            tk.Label(box, text=txt, font=FONTS['small'],
                     bg=C['tbl_head'], fg=C['text2']).pack()

    def _reset_filter(self):
        self.from_var.set('')
        self.to_var.set('')
        self.mat_search_var.set('')
        self._load_materials()

    def _add_material(self):
        dlg = AddMaterialDialog(self.app)
        self.app.wait_window(dlg)
        if dlg.result:
            self._load_materials()

    def _on_double_click(self, event):
        vals = self.table.get_selected()
        if vals:
            # Find material and show delete option
            idx = self.table.tree.index(self.table.tree.focus())
            if idx < len(self.materials):
                mat = self.materials[idx]
                if messagebox.askyesno('Delete', f"Delete material entry '{mat['material_name']}' on {mat['date']}?"):
                    db.delete_material(mat['id'])
                    self._load_materials()

    def _export_pdf(self):
        settings = db.get_settings()
        path, err = exp.export_materials_pdf(self.materials, settings,
                                              self.from_var.get(), self.to_var.get())
        if err:
            messagebox.showerror('Error', f'PDF export failed.\n{err}\n\nInstall: pip install reportlab')
        else:
            messagebox.showinfo('Exported', f'PDF saved to:\n{path}')
            if os.name == 'nt': os.startfile(path)

    def _export_excel(self):
        settings = db.get_settings()
        path, err = exp.export_materials_excel(self.materials, settings,
                                                self.from_var.get(), self.to_var.get())
        if err:
            messagebox.showerror('Error', f'Excel export failed.\n{err}\n\nInstall: pip install openpyxl')
        else:
            messagebox.showinfo('Exported', f'Excel saved to:\n{path}')
            if os.name == 'nt': os.startfile(path)


class GSTBillingPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=C['bg2'])
        self.app = app
        self._build()

    def _build(self):
        top = tk.Frame(self, bg=C['bg2'])
        top.pack(fill='x', padx=20, pady=15)
        tk.Label(top, text='📋 GST Billing', font=FONTS['h2'],
                 bg=C['bg2'], fg=C['text']).pack(side='left')
        StyledButton(top, '+ New Bill', self._new_bill, style='primary').pack(side='right')

        separator(self).pack(fill='x', padx=20)

        # Bills table
        tbl_frame = tk.Frame(self, bg=C['bg2'])
        tbl_frame.pack(fill='both', expand=True, padx=20, pady=10)

        cols = ('bill_no', 'date', 'client', 'subtotal', 'cgst', 'sgst', 'total')
        self.table = StyledTable(tbl_frame, cols)
        self.table.set_columns([
            ('bill_no', 'Bill No', 160), ('date', 'Date', 110),
            ('client', 'Client', 200),
            ('subtotal', 'Subtotal', 110), ('cgst', 'CGST', 90),
            ('sgst', 'SGST', 90), ('total', 'Total', 120)
        ])
        self.table.pack(fill='both', expand=True)

        # Double-click to view/export bill
        self.table.tree.bind('<Double-Button-1>', self._on_bill_select)

        # Action buttons
        action_frame = tk.Frame(self, bg=C['bg2'])
        action_frame.pack(fill='x', padx=20, pady=5)
        tk.Label(action_frame, text='Double-click a bill to view/export',
                 font=FONTS['small'], bg=C['bg2'], fg=C['text2']).pack(side='left')
        StyledButton(action_frame, '🗑 Delete Selected', self._delete_bill, style='danger').pack(side='right')

        self.bills = []
        self._load_bills()

    def _load_bills(self):
        self.bills = db.get_all_bills()
        self.table.clear()
        for b in self.bills:
            self.table.insert((
                b['bill_no'], b['bill_date'], b['client_name'],
                f"Rs.{b['subtotal']:.2f}", f"Rs.{b['cgst_amount']:.2f}",
                f"Rs.{b['sgst_amount']:.2f}", f"Rs.{b['total']:.2f}"
            ))

    def _new_bill(self):
        dlg = GSTBillDialog(self.app)
        self.app.wait_window(dlg)
        if dlg.result:
            self._load_bills()
            # Auto-export PDF
            bills = db.get_all_bills()
            for b in bills:
                if b['bill_no'] == dlg.result:
                    bill_data, items = db.get_bill_with_items(b['id'])
                    settings = db.get_settings()
                    path, err = exp.export_gst_bill_pdf(bill_data, items, settings)
                    if path and not err:
                        if messagebox.askyesno('Bill Created',
                            f"Bill {dlg.result} created!\n\nPDF saved to:\n{path}\n\nOpen PDF now?"):
                            if os.name == 'nt':
                                os.startfile(path)
                    break

    def _on_bill_select(self, event):
        idx = self.table.tree.index(self.table.tree.focus()) if self.table.tree.focus() else None
        if idx is not None and idx < len(self.bills):
            bill_row = self.bills[idx]
            bill_data, items = db.get_bill_with_items(bill_row['id'])
            settings = db.get_settings()
            self._show_bill_actions(bill_data, items, settings)

    def _show_bill_actions(self, bill, items, settings):
        win = tk.Toplevel(self.app)
        win.title(f"Bill: {bill['bill_no']}")
        win.configure(bg=C['bg'])
        win.geometry('500x350')

        # Title
        tb = tk.Frame(win, bg=C['accent'], height=50)
        tb.pack(fill='x')
        tb.pack_propagate(False)
        tk.Label(tb, text=f"Bill: {bill['bill_no']}", font=FONTS['h3'],
                 bg=C['accent'], fg=C['white']).pack(side='left', padx=20, pady=12)

        content = tk.Frame(win, bg=C['bg'], padx=20, pady=20)
        content.pack(fill='both', expand=True)

        for label_text, value in [
            ('Bill No', bill['bill_no']),
            ('Date', bill['bill_date']),
            ('Client', bill['client_name']),
            ('Client GSTIN', bill.get('client_gstin', '-')),
            ('Sub Total', f"Rs. {bill['subtotal']:.2f}"),
            (f"CGST @ {bill['cgst_rate']}%", f"Rs. {bill['cgst_amount']:.2f}"),
            (f"SGST @ {bill['sgst_rate']}%", f"Rs. {bill['sgst_amount']:.2f}"),
            ('GRAND TOTAL', f"Rs. {bill['total']:.2f}"),
        ]:
            row = tk.Frame(content, bg=C['bg'])
            row.pack(fill='x', pady=2)
            tk.Label(row, text=label_text + ':', font=FONTS['label'], width=18,
                     bg=C['bg'], fg=C['text2'], anchor='w').pack(side='left')
            tk.Label(row, text=value, font=FONTS['body'],
                     bg=C['bg'], fg=C['accent2'] if 'TOTAL' in label_text.upper() else C['text'],
                     anchor='w').pack(side='left')

        btn_frame = tk.Frame(content, bg=C['bg'])
        btn_frame.pack(fill='x', pady=15)

        def export_pdf():
            path, err = exp.export_gst_bill_pdf(bill, items, settings)
            if err:
                messagebox.showerror('Error', f'PDF export failed.\n{err}\n\nInstall: pip install reportlab', parent=win)
            else:
                messagebox.showinfo('Exported', f'PDF saved to:\n{path}', parent=win)
                if os.name == 'nt': os.startfile(path)

        def export_excel():
            path, err = exp.export_gst_bill_excel(bill, items, settings)
            if err:
                messagebox.showerror('Error', f'Excel export failed.\n{err}', parent=win)
            else:
                messagebox.showinfo('Exported', f'Excel saved to:\n{path}', parent=win)
                if os.name == 'nt': os.startfile(path)

        StyledButton(btn_frame, '📄 Export PDF', export_pdf, style='accent2').pack(side='left', padx=5)
        StyledButton(btn_frame, '📊 Export Excel', export_excel, style='secondary').pack(side='left', padx=5)
        StyledButton(btn_frame, 'Close', win.destroy, style='flat').pack(side='right')
        win.grab_set()

    def _delete_bill(self):
        idx = self.table.tree.index(self.table.tree.focus()) if self.table.tree.focus() else None
        if idx is None or idx >= len(self.bills):
            messagebox.showwarning('Select Bill', 'Please select a bill first.')
            return
        bill = self.bills[idx]
        if messagebox.askyesno('Confirm Delete', f"Delete bill {bill['bill_no']}?"):
            db.delete_bill(bill['id'])
            self._load_bills()


class SettingsPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=C['bg2'])
        self.app = app
        self._build()

    def _build(self):
        top = tk.Frame(self, bg=C['bg2'])
        top.pack(fill='x', padx=20, pady=15)
        tk.Label(top, text='⚙️ Company Settings', font=FONTS['h2'],
                 bg=C['bg2'], fg=C['text']).pack(side='left')

        separator(self).pack(fill='x', padx=20)

        content = tk.Frame(self, bg=C['bg2'])
        content.pack(padx=40, pady=20, fill='x')
        content.columnconfigure(1, weight=1)

        settings = db.get_settings()
        self.vars = {}
        fields = [
            ('company_name', 'Company Name'),
            ('company_address', 'Address'),
            ('company_gstin', 'GSTIN'),
            ('company_phone', 'Phone'),
            ('company_email', 'Email'),
        ]

        for row, (key, label_text) in enumerate(fields):
            tk.Label(content, text=label_text, font=FONTS['label'],
                     bg=C['bg2'], fg=C['text2']).grid(row=row, column=0, sticky='w', pady=10, padx=(0,20))
            var = tk.StringVar(value=settings.get(key, ''))
            self.vars[key] = var
            tk.Entry(content, textvariable=var, bg=C['input_bg'], fg=C['text'],
                     insertbackground=C['text'], relief='flat', font=FONTS['body'],
                     highlightthickness=1, highlightbackground=C['border'],
                     highlightcolor=C['accent']).grid(row=row, column=1, sticky='ew', pady=10)

        StyledButton(content, '💾 Save Settings', self._save, style='primary').grid(
            row=len(fields), column=1, sticky='e', pady=20)

        # Export dir info
        info_frame = tk.Frame(self, bg=C['bg3'], padx=20, pady=15,
                              highlightbackground=C['border'], highlightthickness=1)
        info_frame.pack(fill='x', padx=40, pady=10)
        tk.Label(info_frame, text='📁 Export Location', font=FONTS['h3'],
                 bg=C['bg3'], fg=C['accent2']).pack(anchor='w')
        exp_dir = exp.get_export_dir()
        tk.Label(info_frame, text=exp_dir, font=FONTS['mono'],
                 bg=C['bg3'], fg=C['text2'], wraplength=600).pack(anchor='w', pady=5)
        tk.Label(info_frame, text='All PDF and Excel exports are saved here automatically.',
                 font=FONTS['small'], bg=C['bg3'], fg=C['text2']).pack(anchor='w')

        # DB Location
        db_frame = tk.Frame(self, bg=C['bg3'], padx=20, pady=15,
                            highlightbackground=C['border'], highlightthickness=1)
        db_frame.pack(fill='x', padx=40, pady=10)
        tk.Label(db_frame, text='🗄️ Database Location (Data persists here)', font=FONTS['h3'],
                 bg=C['bg3'], fg=C['accent2']).pack(anchor='w')
        tk.Label(db_frame, text=db.DB_PATH, font=FONTS['mono'],
                 bg=C['bg3'], fg=C['text2'], wraplength=600).pack(anchor='w', pady=5)
        tk.Label(db_frame, text='Your data is automatically saved and survives app close, restart, or system reboot.',
                 font=FONTS['small'], bg=C['bg3'], fg=C['success']).pack(anchor='w')

    def _save(self):
        for key, var in self.vars.items():
            db.update_setting(key, var.get())
        messagebox.showinfo('Saved', 'Company settings saved successfully!')


class DieselFuelPage(tk.Frame):
    """Standalone Diesel Fuel Details Log with S.No, Date, Vehicle No, Qty(Ltrs), Amount"""

    def __init__(self, parent, app):
        super().__init__(parent, bg=C['bg2'])
        self.app = app
        self.records = []
        self.editing_id = None
        self._build()

    def _build(self):
        # ── Top bar ──
        top = tk.Frame(self, bg=C['bg2'])
        top.pack(fill='x', padx=20, pady=15)
        tk.Label(top, text='⛽ Diesel Fuel Details Log', font=FONTS['h2'],
                 bg=C['bg2'], fg=C['text']).pack(side='left')

        sep = separator(self)
        sep.pack(fill='x', padx=20)

        # ── Main split: form (left) + table (right) ──
        body = tk.Frame(self, bg=C['bg2'])
        body.pack(fill='both', expand=True, padx=20, pady=10)
        body.columnconfigure(0, weight=0)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        # ── Entry Form Card ──
        form_card = tk.Frame(body, bg=C['bg3'], padx=18, pady=18,
                             highlightbackground=C['border'], highlightthickness=1)
        form_card.grid(row=0, column=0, sticky='ns', padx=(0, 12))
        form_card.columnconfigure(1, weight=1)

        tk.Label(form_card, text='Add / Edit Entry', font=FONTS['h3'],
                 bg=C['bg3'], fg=C['accent2']).grid(row=0, column=0, columnspan=2, sticky='w', pady=(0, 10))
        separator(form_card).grid(row=1, column=0, columnspan=2, sticky='ew', pady=(0, 12))

        self.date_var    = tk.StringVar(value=datetime.now().strftime('%Y-%m-%d'))
        self.vehicle_var = tk.StringVar()
        self.qty_var     = tk.StringVar()
        self.amount_var  = tk.StringVar()

        field_defs = [
            ('Date *',         self.date_var,    'YYYY-MM-DD'),
            ('Vehicle No. *',  self.vehicle_var, 'e.g. TN01AB1234'),
            ('Qty (Ltrs) *',   self.qty_var,     'e.g. 50.00'),
            ('Amount (Rs.) *',   self.amount_var,  'e.g. 4500.00'),
        ]

        self._entries = {}
        for i, (lbl, var, hint) in enumerate(field_defs, start=2):
            tk.Label(form_card, text=lbl, font=FONTS['label'],
                     bg=C['bg3'], fg=C['text2']).grid(row=i, column=0, sticky='w', pady=7, padx=(0, 12))
            ent = tk.Entry(form_card, textvariable=var, width=22,
                           bg=C['input_bg'], fg=C['text'], insertbackground=C['text'],
                           relief='flat', font=FONTS['body'],
                           highlightthickness=1,
                           highlightbackground=C['border'],
                           highlightcolor=C['accent'])
            ent.grid(row=i, column=1, sticky='ew', pady=7)
            self._entries[lbl] = ent

        # Buttons row
        btn_row = tk.Frame(form_card, bg=C['bg3'])
        btn_row.grid(row=len(field_defs)+2, column=0, columnspan=2, sticky='ew', pady=(14, 0))
        self.save_btn = StyledButton(btn_row, '💾 Save Entry', self._save_record, style='primary')
        self.save_btn.pack(side='left', padx=(0, 6))
        StyledButton(btn_row, '✖ Clear', self._clear_form, style='flat').pack(side='left')

        self.edit_status = tk.Label(form_card, text='', font=FONTS['small'],
                                    bg=C['bg3'], fg=C['accent2'])
        self.edit_status.grid(row=len(field_defs)+3, column=0, columnspan=2, sticky='w', pady=(6, 0))

        # ── Right: filters + table ──
        right = tk.Frame(body, bg=C['bg2'])
        right.grid(row=0, column=1, sticky='nsew')
        right.rowconfigure(2, weight=1)
        right.columnconfigure(0, weight=1)

        # Filter bar
        fbar = tk.Frame(right, bg=C['bg2'])
        fbar.grid(row=0, column=0, sticky='ew', pady=(0, 6))

        def flbl(t):
            tk.Label(fbar, text=t, font=FONTS['label'], bg=C['bg2'], fg=C['text2']).pack(side='left', padx=(8, 3))

        self.f_from   = tk.StringVar()
        self.f_to     = tk.StringVar()
        self.f_vehicle = tk.StringVar()

        flbl('From:')
        tk.Entry(fbar, textvariable=self.f_from, width=12,
                 bg=C['input_bg'], fg=C['text'], insertbackground=C['text'],
                 relief='flat', font=FONTS['body'],
                 highlightthickness=1, highlightbackground=C['border'],
                 highlightcolor=C['accent']).pack(side='left', padx=3)
        flbl('To:')
        tk.Entry(fbar, textvariable=self.f_to, width=12,
                 bg=C['input_bg'], fg=C['text'], insertbackground=C['text'],
                 relief='flat', font=FONTS['body'],
                 highlightthickness=1, highlightbackground=C['border'],
                 highlightcolor=C['accent']).pack(side='left', padx=3)
        flbl('Vehicle:')
        tk.Entry(fbar, textvariable=self.f_vehicle, width=13,
                 bg=C['input_bg'], fg=C['text'], insertbackground=C['text'],
                 relief='flat', font=FONTS['body'],
                 highlightthickness=1, highlightbackground=C['border'],
                 highlightcolor=C['accent']).pack(side='left', padx=3)

        StyledButton(fbar, '🔍', self._load_records, style='secondary').pack(side='left', padx=4)
        StyledButton(fbar, '↺ Reset', self._reset_filter, style='flat').pack(side='left', padx=2)

        # Export buttons
        StyledButton(fbar, '📄 PDF', self._export_pdf, style='accent2').pack(side='right', padx=3)
        StyledButton(fbar, '📊 Excel', self._export_excel, style='secondary').pack(side='right', padx=3)

        # Summary strip
        self.summary_strip = tk.Frame(right, bg=C['bg3'],
                                      highlightbackground=C['border'], highlightthickness=1)
        self.summary_strip.grid(row=1, column=0, sticky='ew', pady=(0, 6))

        # Table
        tbl_frame = tk.Frame(right, bg=C['bg2'])
        tbl_frame.grid(row=2, column=0, sticky='nsew')

        cols = ('sl_no', 'date', 'vehicle_no', 'qty_liters', 'amount')
        self.table = StyledTable(tbl_frame, cols)
        self.table.set_columns([
            ('sl_no',      'I.No',        60),
            ('date',       'Date',       110),
            ('vehicle_no', 'Vehicle No', 150),
            ('qty_liters', 'Qty (Ltrs)', 110),
            ('amount',     'Amount (Rs.)', 130),
        ])
        self.table.pack(fill='both', expand=True)
        self.table.tree.bind('<Double-Button-1>', self._on_row_double_click)

        tk.Label(right, text='Double-click a row to edit • Delete key to remove',
                 font=FONTS['small'], bg=C['bg2'], fg=C['text2']).grid(row=3, column=0, sticky='w', pady=4)
        self.table.tree.bind('<Delete>', lambda e: self._delete_selected())

        self._load_records()

    # ── Data operations ──────────────────────────────────────────────────────

    def _load_records(self):
        self.records = db.get_diesel_fuels(
            self.f_from.get() or None,
            self.f_to.get() or None,
            self.f_vehicle.get() or None,
        )
        self.table.clear()
        for r in self.records:
            self.table.insert((
                r['sl_no'],
                r['date'],
                r['vehicle_no'],
                f"{r['qty_liters']:.2f}",
                f"Rs. {r['amount']:.2f}",
            ))
        self._update_summary()

    def _update_summary(self):
        for w in self.summary_strip.winfo_children():
            w.destroy()
        total_qty = sum(r['qty_liters'] for r in self.records)
        total_amt = sum(r['amount'] for r in self.records)
        for label_text, val, col in [
            ('Total Entries', len(self.records), C['text']),
            ('Total Qty (Ltrs)', f'{total_qty:.2f} L', C['accent2']),
            ('Total Amount', f'Rs. {total_amt:,.2f}', C['accent']),
        ]:
            box = tk.Frame(self.summary_strip, bg=C['tbl_head'], padx=16, pady=6)
            box.pack(side='left', padx=6, pady=6)
            tk.Label(box, text=str(val), font=FONTS['h3'],
                     bg=C['tbl_head'], fg=col).pack()
            tk.Label(box, text=label_text, font=FONTS['small'],
                     bg=C['tbl_head'], fg=C['text2']).pack()

    def _save_record(self):
        date_v   = self.date_var.get().strip()
        vehicle  = self.vehicle_var.get().strip()
        if not date_v or not vehicle:
            messagebox.showerror('Error', 'Date and Vehicle No. are required!', parent=self.app)
            return
        try:
            qty    = float(self.qty_var.get() or 0)
            amount = float(self.amount_var.get() or 0)
        except ValueError:
            messagebox.showerror('Error', 'Qty and Amount must be numbers!', parent=self.app)
            return

        if self.editing_id:
            db.update_diesel_fuel(self.editing_id, date_v, vehicle, qty, amount)
            self.editing_id = None
            self.save_btn.config(text='💾 Save Entry')
            self.edit_status.config(text='')
        else:
            db.add_diesel_fuel(date_v, vehicle, qty, amount)

        self._clear_form()
        self._load_records()

    def _clear_form(self):
        self.date_var.set(datetime.now().strftime('%Y-%m-%d'))
        self.vehicle_var.set('')
        self.qty_var.set('')
        self.amount_var.set('')
        self.editing_id = None
        self.save_btn.config(text='💾 Save Entry')
        self.edit_status.config(text='')

    def _reset_filter(self):
        self.f_from.set(''); self.f_to.set(''); self.f_vehicle.set('')
        self._load_records()

    def _on_row_double_click(self, event):
        idx_str = self.table.tree.focus()
        if not idx_str:
            return
        idx = self.table.tree.index(idx_str)
        if idx >= len(self.records):
            return
        rec = self.records[idx]
        self.editing_id = rec['id']
        self.date_var.set(rec['date'])
        self.vehicle_var.set(rec['vehicle_no'])
        self.qty_var.set(str(rec['qty_liters']))
        self.amount_var.set(str(rec['amount']))
        self.save_btn.config(text='✏️ Update Entry')
        self.edit_status.config(text=f"Editing I.No {rec['sl_no']} — click Update to save changes")

    def _delete_selected(self):
        idx_str = self.table.tree.focus()
        if not idx_str:
            return
        idx = self.table.tree.index(idx_str)
        if idx >= len(self.records):
            return
        rec = self.records[idx]
        if messagebox.askyesno('Confirm', f"Delete I.No {rec['sl_no']} — {rec['vehicle_no']} on {rec['date']}?",
                               parent=self.app):
            db.delete_diesel_fuel(rec['id'])
            self._clear_form()
            self._load_records()

    # ── Exports ──────────────────────────────────────────────────────────────

    def _export_pdf(self):
        settings = db.get_settings()
        path, err = exp.export_diesel_pdf(self.records, settings,
                                          self.f_from.get(), self.f_to.get())
        if err:
            messagebox.showerror('Error', f'PDF export failed.\n{err}\nInstall: pip install reportlab', parent=self.app)
        else:
            messagebox.showinfo('Exported', f'PDF saved to:\n{path}', parent=self.app)
            if os.name == 'nt': os.startfile(path)

    def _export_excel(self):
        settings = db.get_settings()
        path, err = exp.export_diesel_excel(self.records, settings,
                                            self.f_from.get(), self.f_to.get())
        if err:
            messagebox.showerror('Error', f'Excel export failed.\n{err}\nInstall: pip install openpyxl', parent=self.app)
        else:
            messagebox.showinfo('Exported', f'Excel saved to:\n{path}', parent=self.app)
            if os.name == 'nt': os.startfile(path)


# ─────────────────────────────────────────────────────────────────────────────

class CementLogPage(tk.Frame):
    """Cement Details Log with Date, Qty, From, To, Details"""

    def __init__(self, parent, app):
        super().__init__(parent, bg=C['bg2'])
        self.app = app
        self.records = []
        self.editing_id = None
        self._build()

    def _build(self):
        top = tk.Frame(self, bg=C['bg2'])
        top.pack(fill='x', padx=20, pady=15)
        tk.Label(top, text='🪨 Cement Details Log', font=FONTS['h2'],
                 bg=C['bg2'], fg=C['text']).pack(side='left')

        separator(self).pack(fill='x', padx=20)

        body = tk.Frame(self, bg=C['bg2'])
        body.pack(fill='both', expand=True, padx=20, pady=10)
        body.columnconfigure(0, weight=0)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        # ── Entry Form ──
        form_card = tk.Frame(body, bg=C['bg3'], padx=18, pady=18,
                             highlightbackground=C['border'], highlightthickness=1)
        form_card.grid(row=0, column=0, sticky='ns', padx=(0, 12))
        form_card.columnconfigure(1, weight=1)

        tk.Label(form_card, text='Add / Edit Entry', font=FONTS['h3'],
                 bg=C['bg3'], fg=C['accent2']).grid(row=0, column=0, columnspan=2, sticky='w', pady=(0, 10))
        separator(form_card).grid(row=1, column=0, columnspan=2, sticky='ew', pady=(0, 12))

        self.date_var     = tk.StringVar(value=datetime.now().strftime('%Y-%m-%d'))
        self.qty_var      = tk.StringVar()
        self.from_var     = tk.StringVar()
        self.to_var       = tk.StringVar()
        self.details_var  = tk.StringVar()

        field_defs = [
            ('Date *',       self.date_var,    'YYYY-MM-DD'),
            ('Qty (Bags) *', self.qty_var,     'e.g. 200'),
            ('From *',       self.from_var,    'Source location'),
            ('To *',         self.to_var,      'Destination'),
            ('Details',      self.details_var, 'Notes / remarks'),
        ]

        for i, (lbl, var, hint) in enumerate(field_defs, start=2):
            tk.Label(form_card, text=lbl, font=FONTS['label'],
                     bg=C['bg3'], fg=C['text2']).grid(row=i, column=0, sticky='w', pady=7, padx=(0, 12))
            width = 28 if lbl == 'Details' else 22
            ent = tk.Entry(form_card, textvariable=var, width=width,
                           bg=C['input_bg'], fg=C['text'], insertbackground=C['text'],
                           relief='flat', font=FONTS['body'],
                           highlightthickness=1,
                           highlightbackground=C['border'],
                           highlightcolor=C['accent'])
            ent.grid(row=i, column=1, sticky='ew', pady=7)

        btn_row = tk.Frame(form_card, bg=C['bg3'])
        btn_row.grid(row=len(field_defs)+2, column=0, columnspan=2, sticky='ew', pady=(14, 0))
        self.save_btn = StyledButton(btn_row, '💾 Save Entry', self._save_record, style='primary')
        self.save_btn.pack(side='left', padx=(0, 6))
        StyledButton(btn_row, '✖ Clear', self._clear_form, style='flat').pack(side='left')

        self.edit_status = tk.Label(form_card, text='', font=FONTS['small'],
                                    bg=C['bg3'], fg=C['accent2'])
        self.edit_status.grid(row=len(field_defs)+3, column=0, columnspan=2, sticky='w', pady=(6, 0))

        # ── Right: filters + table ──
        right = tk.Frame(body, bg=C['bg2'])
        right.grid(row=0, column=1, sticky='nsew')
        right.rowconfigure(2, weight=1)
        right.columnconfigure(0, weight=1)

        # Filter bar
        fbar = tk.Frame(right, bg=C['bg2'])
        fbar.grid(row=0, column=0, sticky='ew', pady=(0, 6))

        def flbl(t):
            tk.Label(fbar, text=t, font=FONTS['label'], bg=C['bg2'], fg=C['text2']).pack(side='left', padx=(8, 3))

        self.f_from  = tk.StringVar()
        self.f_to    = tk.StringVar()
        self.f_loc   = tk.StringVar()

        flbl('From:')
        tk.Entry(fbar, textvariable=self.f_from, width=12,
                 bg=C['input_bg'], fg=C['text'], insertbackground=C['text'],
                 relief='flat', font=FONTS['body'],
                 highlightthickness=1, highlightbackground=C['border'],
                 highlightcolor=C['accent']).pack(side='left', padx=3)
        flbl('To:')
        tk.Entry(fbar, textvariable=self.f_to, width=12,
                 bg=C['input_bg'], fg=C['text'], insertbackground=C['text'],
                 relief='flat', font=FONTS['body'],
                 highlightthickness=1, highlightbackground=C['border'],
                 highlightcolor=C['accent']).pack(side='left', padx=3)
        flbl('Location:')
        tk.Entry(fbar, textvariable=self.f_loc, width=14,
                 bg=C['input_bg'], fg=C['text'], insertbackground=C['text'],
                 relief='flat', font=FONTS['body'],
                 highlightthickness=1, highlightbackground=C['border'],
                 highlightcolor=C['accent']).pack(side='left', padx=3)

        StyledButton(fbar, '🔍', self._load_records, style='secondary').pack(side='left', padx=4)
        StyledButton(fbar, '↺ Reset', self._reset_filter, style='flat').pack(side='left', padx=2)

        StyledButton(fbar, '📄 PDF', self._export_pdf, style='accent2').pack(side='right', padx=3)
        StyledButton(fbar, '📊 Excel', self._export_excel, style='secondary').pack(side='right', padx=3)

        # Summary strip
        self.summary_strip = tk.Frame(right, bg=C['bg3'],
                                      highlightbackground=C['border'], highlightthickness=1)
        self.summary_strip.grid(row=1, column=0, sticky='ew', pady=(0, 6))

        # Table
        tbl_frame = tk.Frame(right, bg=C['bg2'])
        tbl_frame.grid(row=2, column=0, sticky='nsew')

        cols = ('date', 'qty', 'from_loc', 'to_loc', 'details')
        self.table = StyledTable(tbl_frame, cols)
        self.table.set_columns([
            ('date',     'Date',     110),
            ('qty',      'Qty',       90),
            ('from_loc', 'From',     160),
            ('to_loc',   'To',       160),
            ('details',  'Details',  280),
        ])
        self.table.pack(fill='both', expand=True)
        self.table.tree.bind('<Double-Button-1>', self._on_row_double_click)

        tk.Label(right, text='Double-click a row to edit • Delete key to remove',
                 font=FONTS['small'], bg=C['bg2'], fg=C['text2']).grid(row=3, column=0, sticky='w', pady=4)
        self.table.tree.bind('<Delete>', lambda e: self._delete_selected())

        self._load_records()

    # ── Data operations ──────────────────────────────────────────────────────

    def _load_records(self):
        self.records = db.get_cement_logs(
            self.f_from.get() or None,
            self.f_to.get() or None,
            self.f_loc.get() or None,
        )
        self.table.clear()
        for r in self.records:
            self.table.insert((
                r['date'],
                f"{r['qty']:.0f}",
                r.get('from_location', '-'),
                r.get('to_location', '-'),
                r.get('details', '') or '',
            ))
        self._update_summary()

    def _update_summary(self):
        for w in self.summary_strip.winfo_children():
            w.destroy()
        total_qty = sum(r['qty'] for r in self.records)
        for label_text, val, col in [
            ('Total Entries', len(self.records), C['text']),
            ('Total Qty (Bags)', f'{total_qty:.0f}', C['accent2']),
        ]:
            box = tk.Frame(self.summary_strip, bg=C['tbl_head'], padx=20, pady=6)
            box.pack(side='left', padx=6, pady=6)
            tk.Label(box, text=str(val), font=FONTS['h3'],
                     bg=C['tbl_head'], fg=col).pack()
            tk.Label(box, text=label_text, font=FONTS['small'],
                     bg=C['tbl_head'], fg=C['text2']).pack()

    def _save_record(self):
        date_v   = self.date_var.get().strip()
        from_loc = self.from_var.get().strip()
        to_loc   = self.to_var.get().strip()
        if not date_v or not from_loc or not to_loc:
            messagebox.showerror('Error', 'Date, From, and To are required!', parent=self.app)
            return
        try:
            qty = float(self.qty_var.get() or 0)
        except ValueError:
            messagebox.showerror('Error', 'Qty must be a number!', parent=self.app)
            return

        if self.editing_id:
            db.update_cement_log(self.editing_id, date_v, qty, from_loc, to_loc, self.details_var.get())
            self.editing_id = None
            self.save_btn.config(text='💾 Save Entry')
            self.edit_status.config(text='')
        else:
            db.add_cement_log(date_v, qty, from_loc, to_loc, self.details_var.get())

        self._clear_form()
        self._load_records()

    def _clear_form(self):
        self.date_var.set(datetime.now().strftime('%Y-%m-%d'))
        self.qty_var.set('')
        self.from_var.set('')
        self.to_var.set('')
        self.details_var.set('')
        self.editing_id = None
        self.save_btn.config(text='💾 Save Entry')
        self.edit_status.config(text='')

    def _reset_filter(self):
        self.f_from.set(''); self.f_to.set(''); self.f_loc.set('')
        self._load_records()

    def _on_row_double_click(self, event):
        idx_str = self.table.tree.focus()
        if not idx_str:
            return
        idx = self.table.tree.index(idx_str)
        if idx >= len(self.records):
            return
        rec = self.records[idx]
        self.editing_id = rec['id']
        self.date_var.set(rec['date'])
        self.qty_var.set(str(rec['qty']))
        self.from_var.set(rec.get('from_location', ''))
        self.to_var.set(rec.get('to_location', ''))
        self.details_var.set(rec.get('details', '') or '')
        self.save_btn.config(text='✏️ Update Entry')
        self.edit_status.config(text=f"Editing row {rec['id']} — click Update to save changes")

    def _delete_selected(self):
        idx_str = self.table.tree.focus()
        if not idx_str:
            return
        idx = self.table.tree.index(idx_str)
        if idx >= len(self.records):
            return
        rec = self.records[idx]
        if messagebox.askyesno('Confirm',
                f"Delete cement entry on {rec['date']} ({rec['qty']} bags)?",
                parent=self.app):
            db.delete_cement_log(rec['id'])
            self._clear_form()
            self._load_records()

    # ── Exports ──────────────────────────────────────────────────────────────

    def _export_pdf(self):
        settings = db.get_settings()
        path, err = exp.export_cement_pdf(self.records, settings,
                                          self.f_from.get(), self.f_to.get())
        if err:
            messagebox.showerror('Error', f'PDF export failed.\n{err}\nInstall: pip install reportlab', parent=self.app)
        else:
            messagebox.showinfo('Exported', f'PDF saved to:\n{path}', parent=self.app)
            if os.name == 'nt': os.startfile(path)

    def _export_excel(self):
        settings = db.get_settings()
        path, err = exp.export_cement_excel(self.records, settings,
                                            self.f_from.get(), self.f_to.get())
        if err:
            messagebox.showerror('Error', f'Excel export failed.\n{err}\nInstall: pip install openpyxl', parent=self.app)
        else:
            messagebox.showinfo('Exported', f'Excel saved to:\n{path}', parent=self.app)
            if os.name == 'nt': os.startfile(path)


# ══════════════════════════════════════════════════════════════════════════════
#  MAIN APPLICATION
# ══════════════════════════════════════════════════════════════════════════════

class ConstructionApp(tk.Tk):
    def __init__(self):
        super().__init__()
        db.init_db()

        self.title('Construction Manager Pro')
        self.configure(bg=C['bg'])
        self.minsize(1100, 680)

        # Full screen by default
        try:
            self.state('zoomed')  # Windows
        except:
            self.attributes('-zoomed', True)  # Linux

        # Icon (placeholder)
        self._setup_ui()
        self._show_page('employees')

    def _setup_ui(self):
        # Main layout: sidebar + content
        self.main_frame = tk.Frame(self, bg=C['bg'])
        self.main_frame.pack(fill='both', expand=True)

        # ── Sidebar ──
        sidebar = tk.Frame(self.main_frame, bg=C['bg'], width=220)
        sidebar.pack(side='left', fill='y')
        sidebar.pack_propagate(False)

        # Logo area
        logo_frame = tk.Frame(sidebar, bg=C['accent'], height=70)
        logo_frame.pack(fill='x')
        logo_frame.pack_propagate(False)
        tk.Label(logo_frame, text='🏗️', font=('Segoe UI Emoji', 22),
                 bg=C['accent']).pack(side='left', padx=15, pady=12)
        logo_text = tk.Frame(logo_frame, bg=C['accent'])
        logo_text.pack(side='left')
        tk.Label(logo_text, text='Construction', font=('Segoe UI', 10, 'bold'),
                 bg=C['accent'], fg=C['white']).pack(anchor='w')
        tk.Label(logo_text, text='Manager Pro', font=('Segoe UI', 8),
                 bg=C['accent'], fg='#ffddcc').pack(anchor='w')

        # Nav items
        nav_frame = tk.Frame(sidebar, bg=C['bg'])
        nav_frame.pack(fill='x', pady=10)

        self.nav_buttons = {}
        nav_items = [
            ('employees', '👷  Employees', 'Manage workers & attendance'),
            ('materials', '🧱  Materials', 'Track material deliveries'),
            ('diesel', '⛽  Diesel Fuel Log', 'Vehicle fuel register'),
            ('cement', '🪨  Cement Log', 'Cement movement register'),
            ('billing', '📋  GST Billing', 'Create & print invoices'),
            ('settings', '⚙️  Settings', 'Company configuration'),
        ]

        for page_id, label_text, subtitle in nav_items:
            btn_frame = tk.Frame(nav_frame, bg=C['bg'], cursor='hand2')
            btn_frame.pack(fill='x', padx=8, pady=3)
            btn_frame.bind('<Button-1>', lambda e, pid=page_id: self._show_page(pid))

            tk.Label(btn_frame, text=label_text, font=FONTS['btn'],
                     bg=C['bg'], fg=C['text'], anchor='w',
                     padx=15, pady=8).pack(fill='x')
            tk.Label(btn_frame, text=subtitle, font=FONTS['small'],
                     bg=C['bg'], fg=C['text2'], anchor='w', padx=15).pack(fill='x')

            btn_frame.bind('<Enter>', lambda e, f=btn_frame: f.config(bg=C['bg3']))
            btn_frame.bind('<Leave>', lambda e, f=btn_frame: self._reset_nav_item(f))

            # Also bind children
            for child in btn_frame.winfo_children():
                child.bind('<Button-1>', lambda e, pid=page_id: self._show_page(pid))

            self.nav_buttons[page_id] = btn_frame

        # Version at bottom
        tk.Frame(sidebar, bg=C['separator'], height=1).pack(fill='x', side='bottom', pady=5)
        tk.Label(sidebar, text='v1.0  •  Data auto-saved',
                 font=FONTS['small'], bg=C['bg'], fg=C['text2']).pack(side='bottom', pady=5)

        # ── Content area ──
        self.content_area = tk.Frame(self.main_frame, bg=C['bg2'])
        self.content_area.pack(side='left', fill='both', expand=True)

        # Pages
        self.pages = {}

    def _reset_nav_item(self, frame):
        page_id = [k for k, v in self.nav_buttons.items() if v == frame]
        if page_id and page_id[0] == self.current_page:
            frame.config(bg=C['accent'])
            for child in frame.winfo_children():
                child.config(bg=C['accent'])
        else:
            frame.config(bg=C['bg'])
            for child in frame.winfo_children():
                child.config(bg=C['bg'])

    def _show_page(self, page_id):
        self.current_page = page_id

        # Update nav highlight
        for pid, frame in self.nav_buttons.items():
            bg = C['accent'] if pid == page_id else C['bg']
            frame.config(bg=bg)
            for child in frame.winfo_children():
                child.config(bg=bg)

        # Clear content
        for w in self.content_area.winfo_children():
            w.destroy()

        # Create/show page
        page_classes = {
            'employees': EmployeesPage,
            'materials': MaterialsPage,
            'diesel': DieselFuelPage,
            'cement': CementLogPage,
            'billing': GSTBillingPage,
            'settings': SettingsPage,
        }

        page_class = page_classes.get(page_id)
        if page_class:
            page = page_class(self.content_area, self)
            page.pack(fill='both', expand=True)

# ══════════════════════════════════════════════════════════════════════════════

def main():
    app = ConstructionApp()
    app.mainloop()

if __name__ == '__main__':
    main()
