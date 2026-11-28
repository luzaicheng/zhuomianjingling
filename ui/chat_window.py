# ui/chat_window.py
import tkinter as tk
import queue


class ChatWindow:
    def __init__(self, input_queue, reply_queue):
        self.input_queue = input_queue
        self.reply_queue = reply_queue

        self.root = tk.Tk()
        self.root.title("和精灵聊天")
        self.root.geometry("350x450")
        self.root.attributes("-topmost", True)  # 永久置顶
        self.root.configure(bg="#f5f5f7")

        self.root.protocol("WM_DELETE_WINDOW", self.hide)
        self.root.withdraw()  # 启动时隐藏

        # 👇 核心修复：先把底部的输入区打包到窗口底部，保证它永远不会被挤压
        frame_bottom = tk.Frame(self.root, bg="#f5f5f7")
        frame_bottom.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=10)

        self.entry = tk.Entry(frame_bottom, font=("Microsoft YaHei", 11))
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=5)
        self.entry.bind("<Return>", self.send_message)

        btn = tk.Button(frame_bottom, text="发送", bg="#007aff", fg="white",
                        font=("Microsoft YaHei", 10, "bold"), borderwidth=0, command=self.send_message)
        btn.pack(side=tk.RIGHT, padx=(5, 0), ipadx=10, ipady=3)

        # 👇 再把聊天记录区打包到剩余的所有空间
        self.chat_display = tk.Text(self.root, bg="#f5f5f7", font=("Microsoft YaHei", 10), wrap="word",
                                    state="disabled")
        self.chat_display.pack(padx=10, pady=(10, 0), fill=tk.BOTH, expand=True)

    def show(self):
        self.root.deiconify()
        self.root.lift()
        self.root.update_idletasks()  # 👈 强制刷新一次布局，防止窗口尺寸没算好
        self.entry.focus_set()

    def hide(self):
        self.root.withdraw()

    def send_message(self, event=None):
        text = self.entry.get().strip()
        if text:
            self.append_text("我", text, "#333333")
            self.input_queue.put(text)
            self.entry.delete(0, tk.END)

    def append_text(self, sender, text, color):
        self.chat_display.config(state="normal")
        self.chat_display.insert(tk.END, f"{sender}: ", (sender,))
        self.chat_display.insert(tk.END, f"{text}\n\n")
        self.chat_display.tag_config(sender, foreground=color, font=("Microsoft YaHei", 10, "bold"))
        self.chat_display.config(state="disabled")
        self.chat_display.see(tk.END)

    def update(self):
        try:
            self.root.update()
            while True:
                reply = self.reply_queue.get_nowait()
                self.append_text("精灵", reply, "#007aff")
        except queue.Empty:
            pass
        except tk.TclError:
            pass