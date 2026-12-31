import tkinter as tk
import re


def copy_without_whitespace(event=None):
    # 入力欄の全文を取得
    text = input_text.get("1.0", tk.END)

    # スペース、改行、タブなどの空白文字をすべて削除
    cleaned_text = re.sub(r"\s+", "", text)
    cleaned_text = re.sub(r"FukiSaito","",cleaned_text)

    # クリップボードを更新
    root.clipboard_clear()
    root.clipboard_append(cleaned_text)
    root.update()

    status_label.config(
        text=f"コピー済み：{len(cleaned_text)}文字"
    )


root = tk.Tk()
root.title("空白削除コピー")
root.geometry("500x350")

input_text = tk.Text(
    root,
    wrap="word",
    font=("", 12)
)
input_text.pack(
    fill="both",
    expand=True,
    padx=10,
    pady=(10, 5)
)

status_label = tk.Label(
    root,
    text="ここにテキストを入力してください"
)
status_label.pack(pady=(0, 10))

# 入力内容が変わるたびに実行
input_text.bind("<KeyRelease>", copy_without_whitespace)

# マウスで貼り付けた場合などにも対応
input_text.bind("<<Paste>>", lambda event: root.after(10, copy_without_whitespace))
input_text.bind("<<Cut>>", lambda event: root.after(10, copy_without_whitespace))

root.mainloop()