#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Рассылка писем через SMTP с подтверждением по 6-значному коду

import os
import sys
import ssl
import time
import random
import smtplib
import threading
import mimetypes
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from email.message import EmailMessage
from email.utils import formataddr, make_msgid


SMTP_ПО_УМОЛЧАНИЮ = "smtp.gmail.com"
ПОРТ_ПО_УМОЛЧАНИЮ = 587


class ПочтовыйКлиент:
    """Обёртка над SMTP. Хранит адрес, пароль приложения, соединение."""

    def __init__(self, хост, порт, логин, пароль):
        self.хост = хост
        self.порт = порт
        self.логин = логин
        self.пароль = пароль
        self.соединение = None

    def подключиться(self):
        контекст = ssl.create_default_context()
        self.соединение = smtplib.SMTP(self.хост, self.порт, timeout=30)
        self.соединение.ehlo()
        self.соединение.starttls(context=контекст)
        self.соединение.ehlo()
        self.соединение.login(self.логин, self.пароль)

    def отправить(self, получатель, тема, текст, вложение_путь=None):
        сообщение = EmailMessage()
        сообщение["From"] = formataddr(("", self.логин))
        сообщение["To"] = получатель
        сообщение["Subject"] = тема
        сообщение["Message-ID"] = make_msgid()
        сообщение.set_content(текст)

        if вложение_путь and os.path.isfile(вложение_путь):
            with open(вложение_путь, "rb") as f:
                данные = f.read()
            тип, _ = mimetypes.guess_type(вложение_путь)
            основной = тип or "application/octet-stream"
            if "/" in основной:
                подтип = основной.split("/", 1)[1]
            else:
                основной, подтип = "application", "octet-stream"
            имя = os.path.basename(вложение_путь)
            сообщение.add_attachment(
                данные,
                maintype=основной,
                subtype=подтип,
                filename=имя,
            )

        self.соединение.send_message(сообщение)

    def закрыть(self):
        if self.соединение:
            try:
                self.соединение.quit()
            except Exception:
                pass
            self.соединение = None


class Приложение(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Рассылка")
        self.geometry("640x720")
        self.configure(bg="#f4f6f8")
        self.resizable(False, False)

        self.подтверждено = False
        self.ожидаемый_код = None
        self.идёт_рассылка = False
        self.стоп_флаг = False
        self.почтовый_клиент = None

        self._построить_интерфейс()
        self.protocol("WM_DELETE_WINDOW", self._при_закрытии)

    # ========================================================
    # ИНТЕРФЕЙС
    # ========================================================
    def _построить_интерфейс(self):
        # --- SMTP ---
        строка_smtp = tk.Frame(self, bg="#f4f6f8")
        строка_smtp.pack(fill="x", padx=12, pady=(12, 4))
        tk.Label(строка_smtp, text="SMTP", bg="#f4f6f8", font=("Segoe UI", 10)).pack(side="left")
        self.поле_smtp = tk.Entry(строка_smtp, font=("Segoe UI", 10))
        self.поле_smtp.insert(0, f"{SMTP_ПО_УМОЛЧАНИЮ}:{ПОРТ_ПО_УМОЛЧАНИЮ}")
        self.поле_smtp.pack(side="left", fill="x", expand=True, padx=(8, 0))

        # --- Логин / пароль приложения ---
        строка_логин = tk.Frame(self, bg="#f4f6f8")
        строка_логин.pack(fill="x", padx=12, pady=4)
        tk.Label(строка_логин, text="Почта", bg="#f4f6f8", font=("Segoe UI", 10)).pack(side="left")
        self.поле_логин = tk.Entry(строка_логин, font=("Segoe UI", 10))
        self.поле_логин.pack(side="left", fill="x", expand=True, padx=(8, 0))

        строка_пароль = tk.Frame(self, bg="#f4f6f8")
        строка_пароль.pack(fill="x", padx=12, pady=4)
        tk.Label(строка_пароль, text="Пароль приложения", bg="#f4f6f8", font=("Segoe UI", 10)).pack(side="left")
        self.поле_пароль = tk.Entry(строка_пароль, font=("Segoe UI", 10), show="*")
        self.поле_пароль.pack(side="left", fill="x", expand=True, padx=(8, 0))
        self.подсказка_пароль = tk.Label(
            строка_пароль, text="xxxx xxxx xxxx xxxx",
            bg="#f4f6f8", fg="#8a94a6", font=("Segoe UI", 9)
        )
        self.подсказка_пароль.pack(side="left", padx=(8, 0))

        # --- Кнопка подтверждения ---
        рамка_подтверждения = tk.Frame(self, bg="#f4f6f8")
        рамка_подтверждения.pack(fill="x", padx=12, pady=(8, 4))
        self.кнопка_подтвердить = tk.Button(
            рамка_подтверждения, text="Подтвердить", font=("Segoe UI", 10, "bold"),
            bg="#2f6fed", fg="white", activebackground="#2456b8", activeforeground="white",
            relief="flat", cursor="hand2", command=self._запросить_код
        )
        self.кнопка_подтвердить.pack(fill="x")

        # --- Поле для кода ---
        строка_код = tk.Frame(self, bg="#f4f6f8")
        строка_код.pack(fill="x", padx=12, pady=4)
        tk.Label(строка_код, text="Код", bg="#f4f6f8", font=("Segoe UI", 10)).pack(side="left")
        self.поле_код = tk.Entry(строка_код, font=("Segoe UI", 10), width=12)
        self.поле_код.pack(side="left", padx=(8, 0))
        self.кнопка_проверить = tk.Button(
            строка_код, text="Проверить код", font=("Segoe UI", 9),
            bg="#6b7280", fg="white", activebackground="#4b5563", activeforeground="white",
            relief="flat", cursor="hand2", command=self._проверить_код,
            state="disabled"
        )
        self.кнопка_проверить.pack(side="left", padx=(8, 0))

        # --- Статус ---
        self.метка_статус = tk.Label(
            self, text="", bg="#f4f6f8", font=("Segoe UI", 11, "bold")
        )
        self.метка_статус.pack(pady=(6, 4))

        # --- Получатели ---
        tk.Label(self, text="Получатели (по одному на строку)", bg="#f4f6f8",
                 font=("Segoe UI", 10)).pack(anchor="w", padx=12, pady=(8, 2))
        self.текст_получатели = tk.Text(self, height=6, font=("Segoe UI", 10))
        self.текст_получатели.pack(fill="x", padx=12)

        # --- Тема ---
        строка_тема = tk.Frame(self, bg="#f4f6f8")
        строка_тема.pack(fill="x", padx=12, pady=(8, 4))
        tk.Label(строка_тема, text="Тема", bg="#f4f6f8", font=("Segoe UI", 10)).pack(side="left")
        self.поле_тема = tk.Entry(строка_тема, font=("Segoe UI", 10))
        self.поле_тема.insert(0, "Important update")
        self.поле_тема.pack(side="left", fill="x", expand=True, padx=(8, 0))

        # --- Текст письма ---
        self.текст_письмо = tk.Text(self, height=5, font=("Segoe UI", 10))
        self.текст_письмо.insert("1.0", "Please check the attached file.")
        self.текст_письмо.pack(fill="x", padx=12, pady=(0, 4))

        # --- Вложение ---
        строка_вложение = tk.Frame(self, bg="#f4f6f8")
        строка_вложение.pack(fill="x", padx=12, pady=4)
        tk.Label(строка_вложение, text="Вложение", bg="#f4f6f8", font=("Segoe UI", 10)).pack(side="left")
        self.поле_вложение = tk.Entry(строка_вложение, font=("Segoe UI", 10))
        self.поле_вложение.pack(side="left", fill="x", expand=True, padx=(8, 4))
        tk.Button(
            строка_вложение, text="...", width=3, font=("Segoe UI", 9),
            relief="flat", bg="#e2e6ec", cursor="hand2",
            command=self._выбрать_вложение
        ).pack(side="left")

        # --- Количество писем / задержка ---
        строка_кол = tk.Frame(self, bg="#f4f6f8")
        строка_кол.pack(fill="x", padx=12, pady=4)
        tk.Label(строка_кол, text="Писем", bg="#f4f6f8", font=("Segoe UI", 10)).pack(side="left")
        self.поле_количество = tk.Entry(строка_кол, width=6, font=("Segoe UI", 10))
        self.поле_количество.insert(0, "1")
        self.поле_количество.pack(side="left", padx=(8, 16))
        tk.Label(строка_кол, text="Задержка между письмами, сек", bg="#f4f6f8",
                 font=("Segoe UI", 10)).pack(side="left")
        self.поле_задержка = tk.Spinbox(строка_кол, from_=1, to=300, width=5,
                                        font=("Segoe UI", 10))
        self.поле_задержка.delete(0, "end")
        self.поле_задержка.insert(0, "3")
        self.поле_задержка.pack(side="left", padx=(8, 0))

        # --- Кнопки ---
        рамка_кнопки = tk.Frame(self, bg="#f4f6f8")
        рамка_кнопки.pack(fill="x", padx=12, pady=(10, 4))
        self.кнопка_старт = tk.Button(
            рамка_кнопки, text="Начать рассылку", font=("Segoe UI", 10, "bold"),
            bg="#e2e6ec", fg="#1f2937", relief="flat", cursor="hand2",
            command=self._начать_рассылку, state="disabled"
        )
        self.кнопка_старт.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.кнопка_стоп = tk.Button(
            рамка_кнопки, text="Стоп", font=("Segoe UI", 10, "bold"),
            bg="#e2e6ec", fg="#1f2937", relief="flat", cursor="hand2",
            command=self._остановить_рассылку, state="disabled"
        )
        self.кнопка_стоп.pack(side="left", fill="x", expand=True)

        # --- Прогресс-бар ---
        self.прогресс = ttk.Progressbar(self, orient="horizontal", mode="determinate")
        self.прогресс.pack(fill="x", padx=12, pady=(8, 4))

        # --- Лог ---
        tk.Label(self, text="Лог", bg="#f4f6f8", font=("Segoe UI", 10)).pack(anchor="w", padx=12, pady=(6, 2))
        self.текст_лог = tk.Text(self, height=8, font=("Consolas", 9), state="disabled")
        self.текст_лог.pack(fill="both", expand=True, padx=12, pady=(0, 12))

    # ========================================================
    # ЛОГ И СТАТУС
    # ========================================================
    def _лог(self, сообщение):
        self.текст_лог.configure(state="normal")
        self.текст_лог.insert("end", f"{time.strftime('%H:%M:%S')}  {сообщение}\n")
        self.текст_лог.see("end")
        self.текст_лог.configure(state="disabled")

    def _статус(self, текст, цвет="#1f2937"):
        self.метка_статус.configure(text=текст, fg=цвет)

    # ========================================================
    # ПОДТВЕРЖДЕНИЕ ПО КОДУ
    # ========================================================
    def _разобрать_smtp(self):
        значение = self.поле_smtp.get().strip()
        if ":" in значение:
            хост, порт = значение.rsplit(":", 1)
            try:
                порт = int(порт)
            except Exception:
                порт = ПОРТ_ПО_УМОЛЧАНИЮ
        else:
            хост = значение or SMTP_ПО_УМОЛЧАНИЮ
            порт = ПОРТ_ПО_УМОЛЧАНИЮ
        return хост.strip(), порт

    def _нормализовать_пароль(self, пароль):
        return пароль.replace(" ", "").strip()

    def _запросить_код(self):
        if self.подтверждено:
            self._лог("Уже подтверждено.")
            return

        логин = self.поле_логин.get().strip()
        пароль = self._нормализовать_пароль(self.поле_пароль.get())
        if not логин or "@" not in логин:
            self._статус("Отказано❌", "#c0392b")
            self._лог("Некорректная почта.")
            return
        if len(пароль) != 16:
            self._статус("Отказано❌", "#c0392b")
            self._лог("Пароль приложения должен быть 16 символов (xxxx xxxx xxxx xxxx).")
            return

        хост, порт = self._разобрать_smtp()
        self.ожидаемый_код = f"{random.randint(0, 999999):06d}"
        self._статус("Отправка кода...", "#2f6fed")
        self.кнопка_подтвердить.configure(state="disabled")

        threading.Thread(
            target=self._отправить_код_в_потоке,
            args=(хост, порт, логин, пароль),
            daemon=True
        ).start()

    def _отправить_код_в_потоке(self, хост, порт, логин, пароль):
        try:
            клиент = ПочтовыйКлиент(хост, порт, логин, пароль)
            клиент.подключиться()
            тема = "Код подтверждения"
            текст = (
                f"Ваш код подтверждения: {self.ожидаемый_код}\n\n"
                f"Никому не сообщайте этот код."
            )
            клиент.отправить(логин, тема, текст)
            клиент.закрыть()
            self.after(0, self._код_отправлен)
        except Exception as e:
            self.after(0, self._код_ошибка, str(e))

    def _код_отправлен(self):
        self._статус("Код отправлен на почту", "#2f6fed")
        self._лог(f"Код отправлен на {self.поле_логин.get().strip()}.")
        self.кнопка_проверить.configure(state="normal")
        self.поле_код.focus_set()
        self.кнопка_подтвердить.configure(state="normal")

    def _код_ошибка(self, ошибка):
        self.ожидаемый_код = None
        self._статус("Отказано❌", "#c0392b")
        self._лог(f"Не удалось отправить код: {ошибка}")
        self.кнопка_подтвердить.configure(state="normal")
        self.кнопка_проверить.configure(state="disabled")

    def _проверить_код(self):
        введён = self.поле_код.get().strip()
        if not self.ожидаемый_код:
            self._статус("Отказано❌", "#c0392b")
            self._лог("Сначала запросите код.")
            return
        if введён == self.ожидаемый_код:
            self.подтверждено = True
            self._статус("Подтверждено✅", "#1e8449")
            self._лог("Подтверждение успешно.")
            self.кнопка_старт.configure(state="normal")
            self.кнопка_подтвердить.configure(state="disabled")
            self.кнопка_проверить.configure(state="disabled")
            self.поле_код.configure(state="disabled")
        else:
            self._статус("Отказано❌", "#c0392b")
            self._лог("Неверный код.")
            self.кнопка_старт.configure(state="disabled")

    # ========================================================
    # ВЛОЖЕНИЕ
    # ========================================================
    def _выбрать_вложение(self):
        путь = filedialog.askopenfilename(title="Выберите файл")
        if путь:
            self.поле_вложение.delete(0, "end")
            self.поле_вложение.insert(0, путь)

    # ========================================================
    # РАССЫЛКА
    # ========================================================
    def _получить_получателей(self):
        сырой = self.текст_получатели.get("1.0", "end").strip()
        return [строка.strip() for строка in сырой.splitlines() if строка.strip()]

    def _начать_рассылку(self):
        if not self.подтверждено:
            self._статус("Отказано❌", "#c0392b")
            return
        получатели = self._получить_получателей()
        if not получатели:
            self._лог("Нет получателей.")
            return
        тема = self.поле_тема.get().strip()
        текст = self.текст_письмо.get("1.0", "end").strip()
        вложение = self.поле_вложение.get().strip() or None
        try:
            количество = int(self.поле_количество.get())
        except Exception:
            количество = 1
        try:
            задержка = int(self.поле_задержка.get())
        except Exception:
            задержка = 3

        if количество < 1:
            self._лог("Количество писем должно быть >= 1.")
            return

        self.идёт_рассылка = True
        self.стоп_флаг = False
        self.кнопка_старт.configure(state="disabled")
        self.кнопка_стоп.configure(state="normal")
        self.прогресс.configure(value=0, maximum=100)

        хост, порт = self._разобрать_smtp()
        логин = self.поле_логин.get().strip()
        пароль = self._нормализовать_пароль(self.поле_пароль.get())

        threading.Thread(
            target=self._рассылка_в_потоке,
            args=(хост, порт, логин, пароль, получатели, тема, текст, вложение, количество, задержка),
            daemon=True
        ).start()

    def _остановить_рассылку(self):
        if self.идёт_рассылка:
            self.стоп_флаг = True
            self._лог("Остановка рассылки...")

    def _обновить_прогресс(self, значение):
        self.прогресс.configure(value=значение)

    def _рассылка_в_потоке(self, хост, порт, логин, пароль,
                          получатели, тема, текст, вложение,
                          количество, задержка):
        всего = len(получатели) * количество
        отправлено = 0
        успешно = 0
        ошибок = 0

        try:
            клиент = ПочтовыйКлиент(хост, порт, логин, пароль)
            клиент.подключиться()
        except Exception as e:
            self.after(0, self._рассылка_ошибка, str(e))
            return

        for _ in range(количество):
            for получатель in получатели:
                if self.стоп_флаг:
                    break
                try:
                    клиент.отправить(получатель, тема, текст, вложение)
                    успешно += 1
                    self.after(0, self._лог, f"Отправлено: {получатель}")
                except Exception as e:
                    ошибок += 1
                    self.after(0, self._лог, f"Ошибка {получатель}: {e}")
                отправлено += 1
                процент = int(отправлено * 100 / всего)
                self.after(0, self._обновить_прогресс, процент)
                if задержка > 0 and отправлено < всего:
                    for _ in range(задержка * 10):
                        if self.стоп_флаг:
                            break
                        time.sleep(0.1)
            if self.стоп_флаг:
                break

        try:
            клиент.закрыть()
        except Exception:
            pass

        self.after(0, self._рассылка_завершена, успешно, ошибок, всего)

    def _рассылка_ошибка(self, ошибка):
        self.идёт_рассылка = False
        self._статус("Отказано❌", "#c0392b")
        self._лог(f"Не удалось подключиться: {ошибка}")
        self.кнопка_старт.configure(state="normal")
        self.кнопка_стоп.configure(state="disabled")

    def _рассылка_завершена(self, успешно, ошибок, всего):
        self.идёт_рассылка = False
        self.кнопка_старт.configure(state="normal")
        self.кнопка_стоп.configure(state="disabled")
        if успешно == всего and ошибок == 0:
            self._статус("Ок✅", "#1e8449")
            self._лог(f"Готово: отправлено {успешно} из {всего}.")
        else:
            self._статус(f"Готово: {успешно}/{всего}", "#b9770e")
            self._лог(f"Завершено: успешно {успешно}, ошибок {ошибок}, всего {всего}.")

    def _при_закрытии(self):
        self.стоп_флаг = True
        self.destroy()


def main():
    app = Приложение()
    app.mainloop()


if __name__ == "__main__":
    main()
