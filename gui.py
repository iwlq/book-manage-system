from pathlib import Path
import os
import tkinter as tk
from tkinter import ttk, messagebox

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent

from main import BookManagement, BorrowManagement
from statistic_analysis import StatisticAnalysis
from user_management import UserManager


# ==================== 配色与字体 ====================

DEEP_GREEN = "#1F3D3A"
BG_CREAM = "#F6F0E4"
IVORY = "#FFFDF7"
ACCENT = "#C96A3D"
ACCENT_DARK = "#A9542E"
DANGER = "#B2453A"
SAGE = "#4F7A63"
TEXT = "#24332F"
MUTED = "#6E7B75"
SAND = "#E7DCC8"
SELECT = "#F0D9BF"

FONT = ("Microsoft YaHei UI", 10)
FONT_BOLD = ("Microsoft YaHei UI", 10, "bold")
FONT_TITLE = ("Microsoft YaHei UI", 18, "bold")
FONT_NUMBER = ("Microsoft YaHei UI", 20, "bold")

ROLE_NAMES = {
    "admin": "管理员",
    "user": "普通用户",
}

BOOK_COLUMNS = ["图书编号", "书名", "作者", "类别", "总数量", "可借阅数"]
BORROW_COLUMNS = [
    "借阅编号", "借阅人", "图书编号", "书名", "借出时间",
    "借阅期限", "还书时间", "是否逾期", "是否还书",
]
RANK_COLUMNS = ["图书编号", "书名", "借阅次数"]


def setup_style(root):
    root.option_add("*Font", FONT)

    style = ttk.Style(root)
    style.theme_use("clam")

    style.configure(
        "Treeview",
        background=IVORY,
        fieldbackground=IVORY,
        foreground=TEXT,
        rowheight=30,
        font=FONT,
        borderwidth=0,
    )
    style.configure(
        "Treeview.Heading",
        background=DEEP_GREEN,
        foreground="#FFFFFF",
        font=FONT_BOLD,
        padding=(8, 8),
    )
    style.map(
        "Treeview.Heading",
        background=[("active", ACCENT)],
    )
    style.map(
        "Treeview",
        background=[("selected", SELECT)],
        foreground=[("selected", TEXT)],
    )

    style.configure(
        "Primary.TButton",
        background=ACCENT,
        foreground="#FFFFFF",
        font=FONT_BOLD,
        padding=(12, 6),
        borderwidth=0,
    )
    style.map(
        "Primary.TButton",
        background=[("active", ACCENT_DARK)],
    )

    style.configure(
        "Secondary.TButton",
        background=SAND,
        foreground=TEXT,
        font=FONT,
        padding=(12, 6),
        borderwidth=0,
    )
    style.map(
        "Secondary.TButton",
        background=[("active", SELECT)],
    )

    style.configure(
        "Danger.TButton",
        background=DANGER,
        foreground="#FFFFFF",
        font=FONT_BOLD,
        padding=(12, 6),
        borderwidth=0,
    )
    style.map(
        "Danger.TButton",
        background=[("active", "#8F342B")],
    )

    style.configure(
        "TNotebook",
        background=BG_CREAM,
        borderwidth=0,
    )
    style.configure(
        "TNotebook.Tab",
        background=IVORY,
        foreground=TEXT,
        font=FONT,
        padding=(18, 9),
    )
    style.map(
        "TNotebook.Tab",
        background=[("selected", ACCENT)],
        foreground=[("selected", "#FFFFFF")],
    )

    style.configure(
        "TEntry",
        fieldbackground=IVORY,
        foreground=TEXT,
        padding=5,
    )
    style.configure(
        "TCombobox",
        fieldbackground=IVORY,
        foreground=TEXT,
        padding=4,
    )
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", IVORY)],
    )


def fill_tree(tree, df, columns, id_column=None):
    """清空 Treeview 并填入 DataFrame，支持隔行变色。"""
    for item in tree.get_children():
        tree.delete(item)

    if df is None or df.empty:
        return

    for index, (_, row) in enumerate(df.iterrows()):
        values = []

        for column in columns:
            value = row[column]
            if pd.isna(value):
                text = ""
            else:
                text = str(value)
                if text == "True":
                    text = "是"
                elif text == "False":
                    text = "否"
            values.append(text)

        tag = "even" if index % 2 == 0 else "odd"

        if id_column is None:
            tree.insert("", "end", values=values, tags=(tag,))
        else:
            tree.insert(
                "",
                "end",
                iid=str(row[id_column]),
                values=values,
                tags=(tag,),
            )


def center_dialog(root, dialog):
    dialog.update_idletasks()
    width = dialog.winfo_reqwidth()
    height = dialog.winfo_reqheight()

    root_width = root.winfo_width() or root.winfo_reqwidth()
    root_height = root.winfo_height() or root.winfo_reqheight()

    x = root.winfo_rootx() + max((root_width - width) // 2, 0)
    y = root.winfo_rooty() + max((root_height - height) // 2, 0)
    dialog.geometry(f"+{x}+{y}")


class LibraryGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("图书借阅管理系统")
        self.root.minsize(1000, 640)

        width, height = 1120, 720
        x = max((self.root.winfo_screenwidth() - width) // 2, 0)
        y = max((self.root.winfo_screenheight() - height) // 2 - 20, 0)
        self.root.geometry(f"{width}x{height}+{x}+{y}")

        setup_style(self.root)

        os.chdir(BASE_DIR)
        self.bm = BookManagement()
        self.br = BorrowManagement(self.bm)
        self.stat = StatisticAnalysis(self.bm)
        self.um = UserManager()

        self.current_user = None
        self.show_login()

    # ==================== 登录 ====================

    def clear_root(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def show_login(self):
        self.clear_root()
        self.current_user = None
        self.root.configure(bg=DEEP_GREEN)

        card = tk.Frame(
            self.root,
            bg=IVORY,
            highlightbackground=SAND,
            highlightthickness=1,
            padx=38,
            pady=30,
        )
        card.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            card,
            text="图书借阅管理系统",
            bg=IVORY,
            fg=DEEP_GREEN,
            font=FONT_TITLE,
        ).grid(row=0, column=0, columnspan=2, pady=(0, 4))

        tk.Label(
            card,
            text="请登录您的账号",
            bg=IVORY,
            fg=MUTED,
            font=FONT,
        ).grid(row=1, column=0, columnspan=2, pady=(0, 22))

        self.username_var = tk.StringVar()
        self.password_var = tk.StringVar()

        tk.Label(
            card,
            text="用户名",
            bg=IVORY,
            fg=TEXT,
            font=FONT,
        ).grid(row=2, column=0, sticky="w", pady=7, padx=(0, 12))

        username_entry = ttk.Entry(
            card,
            textvariable=self.username_var,
            width=26,
        )
        username_entry.grid(row=2, column=1, pady=7)

        tk.Label(
            card,
            text="密码",
            bg=IVORY,
            fg=TEXT,
            font=FONT,
        ).grid(row=3, column=0, sticky="w", pady=7, padx=(0, 12))

        password_entry = ttk.Entry(
            card,
            textvariable=self.password_var,
            width=26,
            show="*",
        )
        password_entry.grid(row=3, column=1, pady=7)

        button_frame = tk.Frame(card, bg=IVORY)
        button_frame.grid(row=4, column=0, columnspan=2, pady=(22, 12))

        ttk.Button(
            button_frame,
            text="登 录",
            style="Primary.TButton",
            width=13,
            command=self.login,
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            button_frame,
            text="退 出",
            style="Secondary.TButton",
            width=9,
            command=self.root.destroy,
        ).pack(side="left")

        tk.Label(
            card,
            text="测试账号：admin / admin123    普通用户：reader1 / 123456",
            bg=IVORY,
            fg=MUTED,
            font=("Microsoft YaHei UI", 8),
        ).grid(row=5, column=0, columnspan=2, pady=(4, 0))

        username_entry.bind("<Return>", lambda event: self.login())
        password_entry.bind("<Return>", lambda event: self.login())
        username_entry.focus_set()

    def login(self):
        username = self.username_var.get().strip()
        password = self.password_var.get()

        user = self.um.login(username, password)
        if user is None:
            messagebox.showerror(
                "登录失败",
                "用户名或密码错误",
                parent=self.root,
            )
            self.password_var.set("")
            return

        self.current_user = user
        self.show_main()

    def logout(self):
        self.current_user = None
        self.show_login()

    # ==================== 主界面 ====================

    def show_main(self):
        self.clear_root()
        self.root.configure(bg=BG_CREAM)

        username = self.current_user["用户名"]
        role = self.current_user["角色"]
        role_name = ROLE_NAMES.get(role, role)

        header = tk.Frame(self.root, bg=DEEP_GREEN, height=68)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="图书借阅管理系统",
            bg=DEEP_GREEN,
            fg=IVORY,
            font=FONT_TITLE,
        ).pack(side="left", padx=24)

        ttk.Button(
            header,
            text="退出登录",
            style="Secondary.TButton",
            command=self.logout,
        ).pack(side="right", padx=(8, 20))

        tk.Label(
            header,
            text=f"当前用户：{username}（{role_name}）",
            bg=DEEP_GREEN,
            fg=IVORY,
            font=FONT,
        ).pack(side="right", padx=(0, 8))

        tk.Frame(self.root, bg=ACCENT, height=3).pack(fill="x")

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=16, pady=(12, 16))

        book_frame = tk.Frame(self.notebook, bg=BG_CREAM)
        self.notebook.add(
            book_frame,
            text="图书管理" if role == "admin" else "图书查询",
        )
        self.build_book_tab(book_frame)

        borrow_frame = tk.Frame(self.notebook, bg=BG_CREAM)
        self.notebook.add(borrow_frame, text="借阅管理")
        self.build_borrow_tab(borrow_frame)

        stat_frame = tk.Frame(self.notebook, bg=BG_CREAM)
        self.notebook.add(stat_frame, text="查询与统计")
        self.build_stat_tab(stat_frame)

        if role == "admin":
            user_frame = tk.Frame(self.notebook, bg=BG_CREAM)
            self.notebook.add(user_frame, text="用户管理")
            self.build_user_tab(user_frame)

        self.refresh_books()
        self.refresh_records()
        self.refresh_stats()
        if role == "admin":
            self.refresh_users()

    def is_admin(self):
        return (
            self.current_user is not None
            and self.current_user["角色"] == "admin"
        )

    def current_username(self):
        if self.current_user is None:
            return ""
        return self.current_user["用户名"]

    def make_tree(self, parent, columns, widths):
        table_frame = tk.Frame(parent, bg=BG_CREAM)
        table_frame.pack(fill="both", expand=True, pady=(12, 0))

        tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse",
        )

        for column, width in zip(columns, widths):
            tree.heading(column, text=column)
            tree.column(column, width=width, minwidth=60, anchor="center")

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=tree.yview,
        )
        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        tree.tag_configure("even", background="#FFF9EE")
        tree.tag_configure("odd", background=IVORY)

        return tree

    def selected_id(self, tree):
        selected = tree.selection()
        if not selected:
            return None
        return selected[0]

    def show_result(self, ok, message):
        if ok:
            messagebox.showinfo("提示", message, parent=self.root)
        else:
            messagebox.showwarning("提示", message, parent=self.root)

    # ==================== 通用弹窗 ====================

    def center_dialog(self, dialog):
        center_dialog(self.root, dialog)

    def open_form(self, title, fields, initial=None, readonly=None,
                  masked=None, choices=None):
        initial = initial or {}
        readonly = set(readonly or ())
        masked = set(masked or ())
        choices = choices or {}

        dialog = tk.Toplevel(self.root)
        dialog.title(title)
        dialog.configure(bg=BG_CREAM)
        dialog.resizable(False, False)
        dialog.transient(self.root)

        body = tk.Frame(dialog, bg=BG_CREAM, padx=24, pady=18)
        body.pack(fill="both", expand=True)

        variables = {}

        for row_index, field in enumerate(fields):
            tk.Label(
                body,
                text=field + "：",
                bg=BG_CREAM,
                fg=TEXT,
                font=FONT,
                anchor="w",
            ).grid(row=row_index, column=0, sticky="w", pady=6, padx=(0, 12))

            variable = tk.StringVar(value=str(initial.get(field, "")))
            variables[field] = variable

            if field in choices:
                widget = ttk.Combobox(
                    body,
                    textvariable=variable,
                    values=choices[field],
                    state="readonly",
                    width=26,
                )
                if variable.get() not in choices[field]:
                    variable.set(choices[field][0])
                widget.current(list(choices[field]).index(variable.get()))
            else:
                state = "readonly" if field in readonly else "normal"
                widget = ttk.Entry(
                    body,
                    textvariable=variable,
                    width=28,
                    show="*" if field in masked else "",
                    state=state,
                )

            widget.grid(row=row_index, column=1, sticky="we", pady=6)

        result = {"saved": False, "data": {}}

        def on_save(event=None):
            result["data"] = {
                field: variables[field].get().strip()
                for field in fields
            }
            result["saved"] = True
            dialog.destroy()

        def on_cancel(event=None):
            dialog.destroy()

        button_frame = tk.Frame(body, bg=BG_CREAM)
        button_frame.grid(
            row=len(fields),
            column=0,
            columnspan=2,
            sticky="e",
            pady=(16, 0),
        )

        ttk.Button(
            button_frame,
            text="保 存",
            style="Primary.TButton",
            command=on_save,
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            button_frame,
            text="取 消",
            style="Secondary.TButton",
            command=on_cancel,
        ).pack(side="left")

        dialog.bind("<Return>", on_save)
        dialog.bind("<Escape>", on_cancel)
        dialog.protocol("WM_DELETE_WINDOW", on_cancel)

        self.center_dialog(dialog)
        dialog.wait_visibility()
        dialog.grab_set()
        self.root.wait_window(dialog)

        if result["saved"]:
            return result["data"]
        return None

    # ==================== 图书管理 ====================

    def build_book_tab(self, parent):
        toolbar = tk.Frame(parent, bg=BG_CREAM)
        toolbar.pack(fill="x", pady=(4, 0))

        tk.Label(
            toolbar,
            text="查询方式：",
            bg=BG_CREAM,
            fg=TEXT,
            font=FONT,
        ).pack(side="left")

        self.book_search_type = ttk.Combobox(
            toolbar,
            values=["图书编号", "书名", "类别", "模糊查询"],
            state="readonly",
            width=10,
        )
        self.book_search_type.set("图书编号")
        self.book_search_type.pack(side="left", padx=(4, 12))

        tk.Label(
            toolbar,
            text="关键词：",
            bg=BG_CREAM,
            fg=TEXT,
            font=FONT,
        ).pack(side="left")

        self.book_keyword_var = tk.StringVar()
        keyword_entry = ttk.Entry(
            toolbar,
            textvariable=self.book_keyword_var,
            width=22,
        )
        keyword_entry.pack(side="left", padx=(4, 8))
        keyword_entry.bind("<Return>", lambda event: self.search_books())

        ttk.Button(
            toolbar,
            text="查 询",
            style="Primary.TButton",
            command=self.search_books,
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            toolbar,
            text="显示全部",
            style="Secondary.TButton",
            command=self.refresh_books,
        ).pack(side="left")

        if self.is_admin():
            actions = tk.Frame(parent, bg=BG_CREAM)
            actions.pack(fill="x", pady=(10, 0))

            ttk.Button(
                actions,
                text="新增图书",
                style="Primary.TButton",
                command=self.add_book,
            ).pack(side="left", padx=(0, 8))

            ttk.Button(
                actions,
                text="修改图书",
                style="Secondary.TButton",
                command=self.edit_book,
            ).pack(side="left", padx=(0, 8))

            ttk.Button(
                actions,
                text="删除图书",
                style="Danger.TButton",
                command=self.delete_book,
            ).pack(side="left")

        self.book_tree = self.make_tree(
            parent,
            BOOK_COLUMNS,
            [90, 170, 110, 100, 80, 90],
        )

        if self.is_admin():
            self.book_tree.bind(
                "<Double-1>",
                lambda event: self.edit_book(),
            )

    def refresh_books(self):
        self.book_tree.delete(*self.book_tree.get_children())
        fill_tree(
            self.book_tree,
            self.bm.bookinfo,
            BOOK_COLUMNS,
            id_column="图书编号",
        )

    def search_books(self):
        search_type_map = {
            "图书编号": "book_id",
            "书名": "book_name",
            "类别": "category",
            "模糊查询": "fuzzy",
        }

        search_type = search_type_map.get(self.book_search_type.get(), "book_id")
        keyword = self.book_keyword_var.get().strip()

        if not keyword:
            messagebox.showwarning(
                "提示",
                "请输入查询关键词",
                parent=self.root,
            )
            return

        result = self.bm.search_book(search_type, keyword)

        self.book_tree.delete(*self.book_tree.get_children())
        fill_tree(
            self.book_tree,
            result,
            BOOK_COLUMNS,
            id_column="图书编号",
        )

        if result.empty:
            messagebox.showinfo(
                "提示",
                "没有找到符合条件的图书",
                parent=self.root,
            )

    def add_book(self):
        info = self.open_form(
            "新增图书",
            BOOK_COLUMNS,
        )
        if info is None:
            return

        ok, message = self.bm.add_book(info)
        self.show_result(ok, message)

        if ok:
            self.refresh_books()
            self.refresh_stats()

    def edit_book(self):
        book_id = self.selected_id(self.book_tree)
        if book_id is None:
            messagebox.showwarning(
                "提示",
                "请先在表格中选择一本图书",
                parent=self.root,
            )
            return

        current = self.bm.search_book("book_id", book_id)
        if current.empty:
            messagebox.showwarning("提示", "该图书不存在", parent=self.root)
            self.refresh_books()
            return

        result = self.open_edit_book_dialog(book_id, current.iloc[0])
        if result is None:
            return

        update_type, new_value = result
        ok, message = self.bm.update_book(book_id, update_type, new_value)
        self.show_result(ok, message)

        if ok:
            self.refresh_books()
            self.refresh_stats()

    def open_edit_book_dialog(self, book_id, row):
        dialog = tk.Toplevel(self.root)
        dialog.title("修改图书")
        dialog.configure(bg=BG_CREAM)
        dialog.resizable(False, False)
        dialog.transient(self.root)

        field_map = {
            "书名": ("book_name", "书名"),
            "作者": ("author", "作者"),
            "类别": ("category", "类别"),
            "总数量": ("total", "总数量"),
            "可借阅数": ("avail", "可借阅数"),
        }

        body = tk.Frame(dialog, bg=BG_CREAM, padx=24, pady=18)
        body.pack(fill="both", expand=True)

        tk.Label(
            body,
            text=f"图书编号：{book_id}",
            bg=BG_CREAM,
            fg=TEXT,
            font=FONT_BOLD,
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 10))

        tk.Label(
            body,
            text="修改项目：",
            bg=BG_CREAM,
            fg=TEXT,
            font=FONT,
        ).grid(row=1, column=0, sticky="w", pady=6, padx=(0, 12))

        field_var = tk.StringVar(value="书名")
        field_combo = ttk.Combobox(
            body,
            textvariable=field_var,
            values=list(field_map.keys()),
            state="readonly",
            width=24,
        )
        field_combo.current(0)
        field_combo.grid(row=1, column=1, sticky="we", pady=6)

        tk.Label(
            body,
            text="新值：",
            bg=BG_CREAM,
            fg=TEXT,
            font=FONT,
        ).grid(row=2, column=0, sticky="w", pady=6, padx=(0, 12))

        value_var = tk.StringVar(value=str(row["书名"]))
        value_entry = ttk.Entry(
            body,
            textvariable=value_var,
            width=26,
        )
        value_entry.grid(row=2, column=1, sticky="we", pady=6)

        def on_field_change(event=None):
            column = field_map[field_var.get()][1]
            value = row[column]
            value_var.set("" if pd.isna(value) else str(value))

        field_combo.bind("<<ComboboxSelected>>", on_field_change)

        result = {"saved": False, "value": None}

        def on_save(event=None):
            update_type = field_map[field_var.get()][0]
            result["value"] = (update_type, value_var.get().strip())
            result["saved"] = True
            dialog.destroy()

        def on_cancel(event=None):
            dialog.destroy()

        button_frame = tk.Frame(body, bg=BG_CREAM)
        button_frame.grid(
            row=3,
            column=0,
            columnspan=2,
            sticky="e",
            pady=(16, 0),
        )

        ttk.Button(
            button_frame,
            text="保 存",
            style="Primary.TButton",
            command=on_save,
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            button_frame,
            text="取 消",
            style="Secondary.TButton",
            command=on_cancel,
        ).pack(side="left")

        dialog.bind("<Return>", on_save)
        dialog.bind("<Escape>", on_cancel)
        dialog.protocol("WM_DELETE_WINDOW", on_cancel)

        self.center_dialog(dialog)
        dialog.wait_visibility()
        dialog.grab_set()
        self.root.wait_window(dialog)

        if result["saved"]:
            return result["value"]
        return None

    def delete_book(self):
        book_id = self.selected_id(self.book_tree)
        if book_id is None:
            messagebox.showwarning(
                "提示",
                "请先在表格中选择一本图书",
                parent=self.root,
            )
            return

        records = self.bm.borrowrecord
        active = records[
            (records["图书编号"] == book_id) &
            (records["是否还书"] == False)
        ]
        if not active.empty:
            messagebox.showwarning(
                "提示",
                "该图书还有未归还记录，请先归还后再删除",
                parent=self.root,
            )
            return

        confirmed = messagebox.askyesno(
            "确认删除",
            f"确定要删除图书 {book_id} 吗？",
            parent=self.root,
        )
        if not confirmed:
            return

        ok, message = self.bm.del_book(book_id)
        self.show_result(ok, message)

        if ok:
            self.refresh_books()
            self.refresh_stats()

    # ==================== 借阅管理 ====================

    def build_borrow_tab(self, parent):
        toolbar = tk.Frame(parent, bg=BG_CREAM)
        toolbar.pack(fill="x", pady=(4, 0))

        tk.Label(
            toolbar,
            text="显示：",
            bg=BG_CREAM,
            fg=TEXT,
            font=FONT,
        ).pack(side="left")

        self.record_filter = ttk.Combobox(
            toolbar,
            values=["全部", "未归还", "历史记录", "逾期记录"],
            state="readonly",
            width=10,
        )
        self.record_filter.set("全部")
        self.record_filter.pack(side="left", padx=(4, 10))
        self.record_filter.bind(
            "<<ComboboxSelected>>",
            lambda event: self.refresh_records(),
        )

        ttk.Button(
            toolbar,
            text="刷 新",
            style="Secondary.TButton",
            command=self.refresh_records,
        ).pack(side="left")

        ttk.Button(
            toolbar,
            text="还 书",
            style="Danger.TButton",
            command=self.return_book,
        ).pack(side="right", padx=(8, 0))

        ttk.Button(
            toolbar,
            text="借 书",
            style="Primary.TButton",
            command=self.borrow_book,
        ).pack(side="right")

        self.record_tree = self.make_tree(
            parent,
            BORROW_COLUMNS,
            [90, 85, 75, 100, 95, 75, 95, 75, 75],
        )

    def get_filtered_records(self):
        records = self.bm.borrowrecord.copy()

        if not self.is_admin():
            records = records[records["借阅人"] == self.current_username()]

        status = self.record_filter.get()
        if status == "未归还":
            records = records[records["是否还书"] == False]
        elif status == "历史记录":
            records = records[records["是否还书"] == True]
        elif status == "逾期记录":
            records = records[records["是否逾期"] == True]

        return records

    def refresh_records(self):
        records = self.get_filtered_records()
        self.record_tree.delete(*self.record_tree.get_children())
        fill_tree(
            self.record_tree,
            records,
            BORROW_COLUMNS,
            id_column="借阅编号",
        )

    def borrow_book(self):
        initial = {"借阅期限": "30"}
        readonly = set()

        if not self.is_admin():
            initial["借阅人"] = self.current_username()
            readonly.add("借阅人")

        info = self.open_form(
            "借书",
            ["图书编号", "借阅人", "借阅期限"],
            initial=initial,
            readonly=readonly,
            choices={"借阅期限": ["30", "60"]},
        )
        if info is None:
            return

        ok, message = self.br.add_record(
            info["图书编号"],
            info["借阅人"],
            info["借阅期限"],
        )
        self.show_result(ok, message)

        if ok:
            self.refresh_records()
            self.refresh_books()
            self.refresh_stats()

    def return_book(self):
        borrow_id = self.selected_id(self.record_tree)
        if borrow_id is None:
            messagebox.showwarning(
                "提示",
                "请先在表格中选择一条借阅记录",
                parent=self.root,
            )
            return

        records = self.br.search_record("borrow_id", borrow_id)
        if records.empty:
            messagebox.showwarning("提示", "记录不存在", parent=self.root)
            self.refresh_records()
            return

        record = records.iloc[0]

        if bool(record["是否还书"]):
            messagebox.showinfo("提示", "该记录已经归还", parent=self.root)
            return

        if not self.is_admin() and record["借阅人"] != self.current_username():
            messagebox.showwarning(
                "提示",
                "只能归还自己的借阅记录",
                parent=self.root,
            )
            return

        confirmed = messagebox.askyesno(
            "确认还书",
            f"确认归还借阅记录 {borrow_id} 吗？",
            parent=self.root,
        )
        if not confirmed:
            return

        ok, message = self.br.del_record(borrow_id)
        self.show_result(ok, message)

        if ok:
            self.refresh_records()
            self.refresh_books()
            self.refresh_stats()

    # ==================== 查询与统计 ====================

    def build_stat_tab(self, parent):
        cards = tk.Frame(parent, bg=BG_CREAM)
        cards.pack(fill="x", pady=(8, 0))

        self.stat_total_var = tk.StringVar(value="0")
        self.stat_available_var = tk.StringVar(value="0")
        self.stat_record_var = tk.StringVar(value="0")
        self.stat_active_var = tk.StringVar(value="0")
        self.stat_overdue_var = tk.StringVar(value="0")

        card_items = [
            ("图书总量", self.stat_total_var),
            ("可借总量", self.stat_available_var),
            ("借阅记录", self.stat_record_var),
            (
                "当前未归还" if self.is_admin() else "我的未归还",
                self.stat_active_var,
            ),
            (
                "逾期记录" if self.is_admin() else "我的逾期",
                self.stat_overdue_var,
            ),
        ]

        for index, (title, variable) in enumerate(card_items):
            cards.columnconfigure(index, weight=1, uniform="stat")

            card = tk.Frame(
                cards,
                bg=IVORY,
                highlightbackground=SAND,
                highlightthickness=1,
                padx=14,
                pady=10,
            )
            card.grid(
                row=0,
                column=index,
                sticky="nsew",
                padx=(0 if index == 0 else 5, 0 if index == 4 else 5),
            )

            tk.Label(
                card,
                text=title,
                bg=IVORY,
                fg=MUTED,
                font=FONT,
            ).pack(anchor="w")

            tk.Label(
                card,
                textvariable=variable,
                bg=IVORY,
                fg=ACCENT,
                font=FONT_NUMBER,
            ).pack(anchor="w", pady=(2, 0))

        toolbar = tk.Frame(parent, bg=BG_CREAM)
        toolbar.pack(fill="x", pady=(14, 0))

        ttk.Button(
            toolbar,
            text="刷新统计",
            style="Secondary.TButton",
            command=self.refresh_stats,
        ).pack(side="left")

        if self.is_admin():
            ttk.Button(
                toolbar,
                text="逾期检测",
                style="Primary.TButton",
                command=self.run_overdue_check,
            ).pack(side="left", padx=(8, 0))

        tk.Label(
            parent,
            text="借阅排行榜（前10）",
            bg=BG_CREAM,
            fg=TEXT,
            font=FONT_BOLD,
        ).pack(anchor="w", pady=(18, 0))

        self.rank_tree = self.make_tree(
            parent,
            RANK_COLUMNS,
            [100, 220, 120],
        )

    def refresh_stats(self):
        total, available = self.stat.book_count()
        self.stat_total_var.set(str(int(total)))
        self.stat_available_var.set(str(int(available)))
        self.stat_record_var.set(str(int(self.stat.record_count())))

        records = self.bm.borrowrecord
        if not self.is_admin():
            records = records[records["借阅人"] == self.current_username()]

        active = records[records["是否还书"] == False]
        overdue = records[records["是否逾期"] == True]

        self.stat_active_var.set(str(len(active)))
        self.stat_overdue_var.set(str(len(overdue)))

        ranking = self.stat.borrow_statistic()
        if not ranking.empty:
            ranking = ranking.copy()
            ranking["书名"] = ranking["书名"].fillna("（图书已删除）")
            ranking = ranking.head(10)

        self.rank_tree.delete(*self.rank_tree.get_children())
        fill_tree(self.rank_tree, ranking, RANK_COLUMNS)

    def run_overdue_check(self):
        ok, message = self.br.overdue_check()
        self.show_result(ok, message)

        if ok:
            self.refresh_stats()
            self.refresh_records()

    # ==================== 用户管理 ====================

    def build_user_tab(self, parent):
        toolbar = tk.Frame(parent, bg=BG_CREAM)
        toolbar.pack(fill="x", pady=(4, 0))

        ttk.Button(
            toolbar,
            text="新增用户",
            style="Primary.TButton",
            command=self.add_user,
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            toolbar,
            text="修改密码",
            style="Secondary.TButton",
            command=self.change_password,
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            toolbar,
            text="删除用户",
            style="Danger.TButton",
            command=self.delete_user,
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            toolbar,
            text="刷 新",
            style="Secondary.TButton",
            command=self.refresh_users,
        ).pack(side="left")

        self.user_tree = self.make_tree(
            parent,
            ["用户名", "角色"],
            [180, 140],
        )

    def refresh_users(self):
        users = self.um.users[["用户名", "角色"]].copy()
        users["角色"] = users["角色"].map(ROLE_NAMES).fillna(users["角色"])

        self.user_tree.delete(*self.user_tree.get_children())
        fill_tree(
            self.user_tree,
            users,
            ["用户名", "角色"],
            id_column="用户名",
        )

    def add_user(self):
        info = self.open_form(
            "新增用户",
            ["用户名", "密码", "确认密码", "角色"],
            initial={"角色": "普通用户"},
            masked={"密码", "确认密码"},
            choices={"角色": ["普通用户", "管理员"]},
        )
        if info is None:
            return

        if info["密码"] != info["确认密码"]:
            messagebox.showwarning(
                "提示",
                "两次输入的密码不一致",
                parent=self.root,
            )
            return

        role = "admin" if info["角色"] == "管理员" else "user"
        ok, message = self.um.add_user(
            info["用户名"],
            info["密码"],
            role,
        )
        self.show_result(ok, message)

        if ok:
            self.refresh_users()

    def change_password(self):
        username = self.selected_id(self.user_tree)
        if username is None:
            messagebox.showwarning(
                "提示",
                "请先在表格中选择一个用户",
                parent=self.root,
            )
            return

        info = self.open_form(
            f"修改密码 - {username}",
            ["新密码", "确认新密码"],
            masked={"新密码", "确认新密码"},
        )
        if info is None:
            return

        if info["新密码"] != info["确认新密码"]:
            messagebox.showwarning(
                "提示",
                "两次输入的密码不一致",
                parent=self.root,
            )
            return

        ok, message = self.um.change_password(username, info["新密码"])
        self.show_result(ok, message)

    def delete_user(self):
        username = self.selected_id(self.user_tree)
        if username is None:
            messagebox.showwarning(
                "提示",
                "请先在表格中选择一个用户",
                parent=self.root,
            )
            return

        if username == self.current_username():
            messagebox.showwarning(
                "提示",
                "当前登录账号正在使用，请用其他管理员账号删除",
                parent=self.root,
            )
            return

        records = self.bm.borrowrecord
        active = records[
            (records["借阅人"] == username) &
            (records["是否还书"] == False)
        ]
        if not active.empty:
            messagebox.showwarning(
                "提示",
                "该用户还有未归还的借阅记录，请先归还后再删除",
                parent=self.root,
            )
            return

        confirmed = messagebox.askyesno(
            "确认删除",
            f"确定要删除用户 {username} 吗？",
            parent=self.root,
        )
        if not confirmed:
            return

        ok, message = self.um.delete_user(username)
        self.show_result(ok, message)

        if ok:
            self.refresh_users()


def main():
    root = tk.Tk()
    try:
        LibraryGUI(root)
    except Exception as exc:
        messagebox.showerror("启动失败", str(exc), parent=root)
        root.destroy()
        return

    root.mainloop()


if __name__ == "__main__":
    main()
