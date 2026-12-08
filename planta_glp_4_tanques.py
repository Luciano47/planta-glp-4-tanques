"""Simulador educacional de instrumentação e P&ID de GLP.
Não conecta a equipamentos reais. Valores e alarmes são fictícios.
Não utilizar para operação, projeto ou proteção de uma instalação real.
"""
import tkinter as tk
from tkinter import ttk
import random

class App:
    def __init__(self, root):
        self.root = root
        root.title("Planta GLP — P&ID virtual com 4 tanques")
        root.geometry("1100x780")
        self.paused = False
        self.tanks = {
            f"T-10{i}": {"P": p, "N": n, "T": t}
            for i, (p, n, t) in enumerate([(4.0,55,22),(3.6,42,21.5),(3.2,35,21),(3.8,48,22.5)], 1)
        }
        # Somente as 8 válvulas que existem no diagrama: V-101 a V-108
        self.valves = {f"V-{i}": False for i in range(101, 109)}
        self.compressor = False
        ttk.Label(root, text="PLANTA GLP — DIAGRAMA VIRTUAL / SIMULAÇÃO",
                  foreground="#b00020", font=("TkDefaultFont", 14, "bold")).pack(pady=(10,2))
        ttk.Label(root, text="Somente treinamento: sem conexão a PLC ou equipamentos reais.",
                  foreground="#b00020").pack()
        bar = ttk.Frame(root); bar.pack(fill="x", padx=10, pady=6)
        self.run_label = ttk.Label(bar, text="Simulação em execução"); self.run_label.pack(side="left")
        ttk.Button(bar, text="Pausar/retomar", command=self.pause).pack(side="right")
        ttk.Button(bar, text="Reiniciar", command=self.reset).pack(side="right", padx=5)
        self.comp_btn = ttk.Button(bar, text="Compressor virtual: desligado", command=self.toggle_compressor)
        self.comp_btn.pack(side="right", padx=5)

        self.canvas = tk.Canvas(root, height=350, bg="white", highlightthickness=1)
        self.canvas.pack(fill="x", padx=10, pady=5)
        self.canvas.bind("<Configure>", lambda e: self.draw())
        frame = ttk.LabelFrame(root, text="Instrumentação virtual", padding=8)
        frame.pack(fill="x", padx=10, pady=5)
        cols = ("tag","pressao","nivel","temperatura","alarme")
        self.tree = ttk.Treeview(frame, columns=cols, show="headings", height=4)
        for c, title, width in [
            ("tag","Tanque",90),("pressao","Pressão (unid. fictícias)",170),
            ("nivel","Nível (%)",120),("temperatura","Temperatura (°C simulados)",190),
            ("alarme","Estado didático",350)]:
            self.tree.heading(c,text=title); self.tree.column(c,width=width,anchor="center")
        self.tree.pack(fill="x")
        lower = ttk.LabelFrame(root, text="Estados das válvulas e alarmes", padding=8)
        lower.pack(fill="both", expand=True, padx=10, pady=5)
        self.log = tk.Text(lower, height=8, state="disabled", wrap="word")
        self.log.pack(fill="both", expand=True)
        ttk.Label(root, text="Linhas, interligações e resposta das válvulas são ilustrativas, não simulam a física real do GLP.",
                  foreground="#555").pack(pady=(0,8))
        self.update_view(); self.draw(); self.tick()

    def draw_valve(self, x, y, tag):
        opened = self.valves[tag]
        color = "#16803c" if opened else "#b3261e"
        self.canvas.create_polygon(x-10,y-9,x,y,x-10,y+9,fill="white",outline=color,width=2,tags=tag)
        self.canvas.create_polygon(x+10,y-9,x,y,x+10,y+9,fill="white",outline=color,width=2,tags=tag)
        self.canvas.create_text(x,y-17,text=tag,fill=color,font=("TkDefaultFont",8,"bold"),tags=tag)
        self.canvas.tag_bind(tag,"<Button-1>",lambda e,v=tag:self.toggle_valve(v))

    def draw(self):
        c=self.canvas; c.delete("all")
        w=max(c.winfo_width(),850)
        c.create_text(w/2,16,text="COLETOR VIRTUAL E TANQUES INTERLIGADOS",font=("TkDefaultFont",11,"bold"))
        c.create_line(60,65,w-60,65,fill="#1680cf",width=4,arrow="last")
        c.create_text(70,48,text="Coletor ilustrativo",anchor="w",fill="#1680cf")
        xs=[w*.13,w*.37,w*.61,w*.85]; y=170
        for idx,(tag,x) in enumerate(zip(self.tanks,xs)):
            c.create_line(x,65,x,y-45,fill="#1680cf",width=4)
            self.draw_valve(x,(65+y-45)/2,f"V-{101+idx}")
            c.create_oval(x-58,y-30,x-42,y+30,outline="#555",width=2,fill="#e5edf2")
            c.create_rectangle(x-50,y-30,x+50,y+30,outline="#555",width=2,fill="#f5f7f8")
            c.create_oval(x+42,y-30,x+58,y+30,outline="#555",width=2,fill="#e5edf2")
            s=self.tanks[tag]; fh=54*s["N"]/100
            c.create_rectangle(x-47,y+27-fh,x+47,y+27,fill="#77bce8",outline="")
            c.create_text(x,y,text=tag,font=("TkDefaultFont",11,"bold"))
            c.create_text(x,y+45,text=f'P {s["P"]:.1f} | N {s["N"]:.0f}% | T {s["T"]:.1f}°C',font=("TkDefaultFont",8))
        link_y=255
        for i in range(3):
            c.create_line(xs[i],y+31,xs[i],link_y,fill="#1680cf",width=4)
            c.create_line(xs[i],link_y,xs[i+1],link_y,fill="#1680cf",width=4)
            self.draw_valve((xs[i]+xs[i+1])/2,link_y,f"V-{105+i}")
        c.create_line(xs[1],link_y,xs[1],310,fill="#d58b00",width=4)
        c.create_line(xs[1],310,w/2-80,310,fill="#d58b00",width=4)
        self.draw_valve(w/2-95,310,"V-108")
        c.create_rectangle(w/2-75,288,w/2+85,332,fill="#e8f1e5",outline="#444",width=2)
        c.create_text(w/2+5,310,text="COMPRESSOR VIRTUAL",font=("TkDefaultFont",9,"bold"))
        c.create_text(w-10,340,text="Azul: linhas ilustrativas | Laranja: ramal do compressor",anchor="e",fill="#555")

    def toggle_valve(self, tag):
        self.valves[tag]=not self.valves[tag]
        self.update_view(); self.draw()

    def toggle_compressor(self):
        self.compressor=not self.compressor
        self.comp_btn.config(text="Compressor virtual: "+("ligado" if self.compressor else "desligado"))
        self.update_view()

    def pause(self):
        self.paused=not self.paused
        self.run_label.config(text="Simulação pausada" if self.paused else "Simulação em execução")

    def reset(self):
        self.paused = False
        self.run_label.config(text="Simulação em execução")
        initial=[(4.0,55,22),(3.6,42,21.5),(3.2,35,21),(3.8,48,22.5)]
        for tag,vals in zip(self.tanks,initial):
            self.tanks[tag]={"P":vals[0],"N":vals[1],"T":vals[2]}
        for tag in self.valves:self.valves[tag]=False
        self.compressor=False
        self.comp_btn.config(text="Compressor virtual: desligado")
        self.update_view();self.draw()

    def update_view(self):
        for item in self.tree.get_children(): self.tree.delete(item)
        alarms=[]
        for tag,s in self.tanks.items():
            a=[]
            if s["P"]>8:a.append("Pressão alta*")
            if s["P"]<1:a.append("Pressão baixa*")
            if s["N"]>90:a.append("Nível alto*")
            if s["N"]<10:a.append("Nível baixo*")
            if s["T"]>40:a.append("Temperatura alta*")
            if s["T"]<0:a.append("Temperatura baixa*")
            status=", ".join(a) if a else "Normal na simulação"
            self.tree.insert("","end",values=(tag,f'{s["P"]:.2f}',f'{s["N"]:.1f}',f'{s["T"]:.1f}',status))
            if a:alarms.append(f"{tag}: {status}")
        valve_status=[f"{k}: {'ABERTA' if v else 'FECHADA'}" for k,v in self.valves.items()]
        text=("VÁLVULAS VIRTUAIS\n"+"\n".join(valve_status)
              +f"\n\nCOMPRESSOR VIRTUAL: {'LIGADO' if self.compressor else 'DESLIGADO'}"
              +"\n\nALARMES DIDÁTICOS\n"+("\n".join(alarms) if alarms else "Nenhum alarme didático ativo."))
        self.log.config(state="normal");self.log.delete("1.0","end");self.log.insert("end",text);self.log.config(state="disabled")

    def tick(self):
        if not self.paused:
            for s in self.tanks.values():
                s["P"]=max(.2,min(9.8,s["P"]+random.uniform(-.08,.08)))
                s["N"]=max(0,min(100,s["N"]+random.uniform(-.12,.12)))
                s["T"]=max(-5,min(55,s["T"]+random.uniform(-.2,.2)))
            # Efeito didático do compressor: com ele ligado E a válvula do
            # ramal (V-108) aberta, a pressão dos tanques sobe aos poucos.
            if self.compressor and self.valves["V-108"]:
                for s in self.tanks.values():
                    s["P"]=max(.2,min(9.8,s["P"]+.04))
            self.update_view();self.draw()
        self.root.after(1000,self.tick)

if __name__=="__main__":
    root=tk.Tk()
    try:ttk.Style().theme_use("clam")
    except tk.TclError:pass
    App(root);root.mainloop()
