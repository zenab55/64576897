from tkinter import *
from tkinter import messagebox, Toplevel, StringVar
from tkinter.ttk import Combobox, Notebook, Style
import winsound  # لإضافة صوت الفرح

# =============================
# ألوان كحلي رسمية
# =============================
BG = "#0b1f3a"
CARD = "#142c4f"
PRIMARY = "#1f3c88"
ACCENT = "#3f72af"
TEXT = "#ffffff"
BTN_BG = "#1f3c88"
BTN_FG = "#ffffff"

# =============================
# الكلاسات الأصلية بدون تغيير
# =============================
class Participant:
    def __init__(self, name, is_team=False):
        self.name = name
        self.is_team = is_team
        self.members = []
        self.scores = {}

class Event:
    def __init__(self, name, event_type):
        self.name = name
        self.type = event_type

class ScoreSystem:
    def __init__(self):
        self.participants = []
        self.events = []

    def add_participant(self, name, is_team=False):
        if len(self.participants) >= 20:
            return "max_participants"
        if is_team:
            teams_count = len([p for p in self.participants if p.is_team])
            existing_team = self.get_participant(name)
            if existing_team:
                if len(existing_team.members) >= 5:
                    return "team_full"
                return existing_team
            team = Participant(name, True)
            self.participants.append(team)
            return team
        else:
            if self.get_participant(name):
                return "exists"
            p = Participant(name, False)
            self.participants.append(p)
            return p

    def add_member_to_team(self, team_name, member_name):
        team = self.get_participant(team_name)
        if team and team.is_team:
            if len(team.members) < 5:
                team.members.append(member_name)
                return len(team.members)
            else:
                return "team_full"
        return "not_found"

    def add_event(self, event):
        if len(self.events) >= 5:
            return "max_events"
        self.events.append(event)
        return "success"

    def record_score(self, participant_name, event_name, points):
        p = self.get_participant(participant_name)
        if not p:
            return "fail"
        if event_name in p.scores:
            p.scores[event_name] += points
        else:
            p.scores[event_name] = points
        return "success"

    def get_participant(self, name):
        for p in self.participants:
            if p.name == name:
                return p
        return None

    def get_scoreboard(self):
        board = {p.name: sum(p.scores.values()) for p in self.participants}
        return dict(sorted(board.items(), key=lambda x: x[1], reverse=True))

# =============================
# الواجهة الجديدة بتبويبات
# =============================
class MainApp:
    def __init__(self, root):
        self.root = root
        self.root.title("University Championship System")
        self.root.geometry("950x600")
        self.root.configure(bg=BG)

        try:
            self.root.iconphoto(False, PhotoImage(file="logo.png"))
        except:
            pass

        self.system = ScoreSystem()
        self.show_welcome()

    def show_welcome(self):
        for w in self.root.winfo_children():
            w.destroy()

        try:
            cup_img = PhotoImage(file="logo.png").subsample(3, 3)
            label_img = Label(self.root, image=cup_img, bg=BG)
            label_img.image = cup_img
            label_img.pack(pady=20)
        except:
            pass

        Label(
            self.root,
            text="🏆  اهلا بك في نظام إدارة بطولة الكلية ",
            bg=BG,
            fg=TEXT,
            font=("Arial", 22, "bold")
        ).pack(pady=20)

        Button(
            self.root,
            text="الدخول إلى النظام",
            bg=BTN_BG,
            fg=BTN_FG,
            width=20,
            height=2,
            command=self.open_system
        ).pack(pady=20)

    def open_system(self):
        for w in self.root.winfo_children():
            w.destroy()

        style = Style()
        style.theme_use("clam")
        style.configure("TNotebook", background=BG)
        style.configure("TNotebook.Tab", background=CARD, foreground="black")

        notebook = Notebook(self.root)
        notebook.pack(fill="both", expand=True)

        self.tab_participants = Frame(notebook, bg=BG)
        self.tab_events = Frame(notebook, bg=BG)
        self.tab_scores = Frame(notebook, bg=BG)
        self.tab_board = Frame(notebook, bg=BG)

        notebook.add(self.tab_participants, text="👥 المشاركين")
        notebook.add(self.tab_events, text="📌 الأحداث")
        notebook.add(self.tab_scores, text="📝 تسجيل النقاط")
        notebook.add(self.tab_board, text="📊 لوحة النتائج")

        self.build_participants_tab()
        self.build_events_tab()
        self.build_scores_tab()
        self.build_board_tab()

    def build_participants_tab(self):
        self.name_var = StringVar()

        Label(self.tab_participants, text="اسم المشارك أو الفريق",
              bg=BG, fg=TEXT).pack(pady=10)

        Entry(self.tab_participants, textvariable=self.name_var).pack()

        self.type_var = StringVar(value="individual")
        Radiobutton(self.tab_participants, text="فردي",
                    variable=self.type_var, value="individual",
                    bg=BG, fg=TEXT, selectcolor=PRIMARY).pack()
        Radiobutton(self.tab_participants, text="فريق",
                    variable=self.type_var, value="team",
                    bg=BG, fg=TEXT, selectcolor=PRIMARY).pack()

        Button(self.tab_participants, text="إضافة",
               bg=BTN_BG, fg=BTN_FG,
               command=self.add_participant).pack(pady=10)

        self.participants_list = Listbox(self.tab_participants)
        self.participants_list.pack(fill="both", expand=True, padx=20, pady=20)

    def add_participant(self):
        name = self.name_var.get().strip()
        if not name:
            messagebox.showwarning("خطأ", "ادخل الاسم")
            return

        if self.type_var.get() == "team":
            team = self.system.add_participant(name, True)
            if team == "max_participants":
                messagebox.showwarning("تحذير", "الحد الاقصى 20 مشارك أو فريق")
                return

            win = Toplevel(self.root)
            win.configure(bg=BG)
            win.title("أعضاء الفريق")

            # العنوان داخل النافذة
            Label(win, text="ادخل أسماء أعضاء الفريق", font=("Arial", 14, "bold"),
                  bg=BG, fg=TEXT).pack(pady=10)

            entries = []
            for i in range(5):
                e = Entry(win)
                e.pack(pady=5)
                entries.append(e)

            def save():
                members = [e.get().strip() for e in entries]
                if "" in members:
                    messagebox.showwarning("تحذير", "يجب إدخال أسماء جميع أعضاء الفريق الخمسة")
                    return
                for member in members:
                    self.system.add_member_to_team(name, member)
                win.destroy()
                self.refresh_list()
                self.update_combos()

            Button(win, text="حفظ", bg=BTN_BG, fg=BTN_FG,
                   command=save).pack(pady=10)
        else:
            result = self.system.add_participant(name, False)
            if result == "exists":
                messagebox.showwarning("تحذير", "المشارك موجود")
            elif result == "max_participants":
                messagebox.showwarning("تحذير", "الحد الاقصى 20 مشارك أو فريق")
        self.name_var.set("")
        self.refresh_list()
        self.update_combos()

    def refresh_list(self):
        self.participants_list.delete(0, END)
        for p in self.system.participants:
            self.participants_list.insert(END, p.name)

    def build_events_tab(self):
        self.event_name = StringVar()
        self.event_type = StringVar(value="individual")

        Label(self.tab_events, text="اسم الحدث",
              bg=BG, fg=TEXT).pack(pady=10)
        Entry(self.tab_events, textvariable=self.event_name).pack()

        Radiobutton(self.tab_events, text="فردي",
                    variable=self.event_type, value="individual",
                    bg=BG, fg=TEXT, selectcolor=PRIMARY).pack()
        Radiobutton(self.tab_events, text="جماعي",
                    variable=self.event_type, value="team",
                    bg=BG, fg=TEXT, selectcolor=PRIMARY).pack()

        Button(self.tab_events, text="إضافة حدث",
               bg=BTN_BG, fg=BTN_FG,
               command=self.add_event).pack(pady=10)

    def add_event(self):
        name = self.event_name.get().strip()
        if not name:
            return
        result = self.system.add_event(Event(name, self.event_type.get()))
        if result == "max_events":
            messagebox.showwarning("تحذير", "مسموح فقط 5 أحداث")
        else:
            messagebox.showinfo("نجاح", "تمت إضافة الحدث")
        self.event_name.set("")
        self.update_combos()

    def build_scores_tab(self):
        Label(self.tab_scores, text="اختر المشارك",
              bg=BG, fg=TEXT).pack(pady=5)

        self.participant_combo = Combobox(self.tab_scores, state="readonly")
        self.participant_combo.pack(pady=5)

        Label(self.tab_scores, text="اختر الحدث",
              bg=BG, fg=TEXT).pack(pady=5)

        self.event_combo = Combobox(self.tab_scores, state="readonly")
        self.event_combo.pack(pady=5)

        Label(self.tab_scores, text="النقاط",
              bg=BG, fg=TEXT).pack(pady=5)

        self.points_var = StringVar()
        Entry(self.tab_scores, textvariable=self.points_var).pack(pady=5)

        Button(self.tab_scores, text="حفظ",
               bg=BTN_BG, fg=BTN_FG,
               command=self.save_score).pack(pady=10)

        Button(self.tab_scores, text="تحديث القوائم",
               bg=ACCENT, fg="black",
               command=self.update_combos).pack()

    def update_combos(self):
        self.participant_combo["values"] = [p.name for p in self.system.participants]
        self.event_combo["values"] = [e.name for e in self.system.events]

    def save_score(self):
        if not self.points_var.get().isdigit():
            messagebox.showwarning("خطأ", "ادخل رقم صحيح")
            return
        result = self.system.record_score(
            self.participant_combo.get(),
            self.event_combo.get(),
            int(self.points_var.get())
        )
        if result == "success":
            messagebox.showinfo("نجاح", "تم تسجيل النقاط")
            self.points_var.set("")

    def build_board_tab(self):
        self.board_list = Listbox(self.tab_board)
        self.board_list.pack(fill="both", expand=True, padx=20, pady=20)

        Button(self.tab_board, text="عرض النتائج",
               bg=BTN_BG, fg=BTN_FG,
               command=self.show_board).pack()

    def show_board(self):
        board = self.system.get_scoreboard()
        self.board_list.delete(0, END)
        for name, score in board.items():
            self.board_list.insert(END, f"{name} : {score}")

        if board:
            winner = list(board.keys())[0]

            # تشغيل صوت فرح تصفيق
            try:
                winsound.PlaySound("SystemAsterisk", winsound.SND_ALIAS)
            except:
                pass

            try:
                win = Toplevel(self.root)
                win.title("🎉 تهانينا للفائز 🎉")
                win.geometry("500x400")
                win.configure(bg=BG)

                Label(win, text="🎊🎊🎊", font=("Arial", 28), bg=BG, fg="yellow").pack(pady=10)
                Label(win, text=f"تهانينا {winner} حصل على المركز الأول!",
                      font=("Arial", 16, "bold"), bg=BG, fg="white").pack(pady=10)
            except:
                messagebox.showinfo("الفائز",
                                    f"تهانينا {winner} حصل على المركز الأول")

# =============================
# تشغيل البرنامج
# =============================
root = Tk()
app = MainApp(root)
root.mainloop()