import os
import queue
import sys
import tempfile
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
import xip3pak
import xip3hdr
KuromaguroDefineAPP = 'Kuromaguro'
KuromaguroDefineFACE = '#c0c0c0'
KuromaguroDefineDEEP = '#808080'
KuromaguroDefineLIGHT = '#ffffff'
KuromaguroDefineNAVY = '#000080'
KuromaguroDefineFONT = ('MS Sans Serif', 8)
KuromaguroDefineSMALL = ('MS Sans Serif', 7)
KuromaguroDefineMONO = ('Courier New', 9)
class PakModel(object):
    def __init__(self):
        self.KuromaguroDefinePath = None
        self.KuromaguroDefinePak = None
        self.KuromaguroDefineReplaced = {}
        self.KuromaguroDefineAdded = []
        self.KuromaguroDefineDropped = set()
        self.KuromaguroDefineCache = {}
    def KuromaguroDoOpen(self, KuromaguroDefinePath):
        KuromaguroDefinePak = xip3pak.Pak(KuromaguroDefinePath)
        self.KuromaguroDefinePath = KuromaguroDefinePath
        self.KuromaguroDefinePak = KuromaguroDefinePak
        self.KuromaguroDefineReplaced.clear()
        self.KuromaguroDefineAdded.clear()
        self.KuromaguroDefineDropped.clear()
        self.KuromaguroDefineCache.clear()
        return KuromaguroDefinePak
    @property
    def KuromaguroDoDirty(self):
        return bool(self.KuromaguroDefineReplaced or self.KuromaguroDefineAdded or self.KuromaguroDefineDropped)
    def KuromaguroDoHeader(self):
        try:
            KuromaguroDefinePad = self.KuromaguroDefinePak.ApplicationXip3pakDoPadPos()
            return xip3hdr.ApplicationXip3hdrDoFields(xip3hdr.ApplicationXip3hdrDoDecode(self.KuromaguroDefinePak.ApplicationXip3pakDefineData[KuromaguroDefinePad:KuromaguroDefinePad + 24]))
        except Exception:
            return None
    def KuromaguroDoRows(self):
        KuromaguroDefineOut = []
        if not self.KuromaguroDefinePak:
            return KuromaguroDefineOut
        for KuromaguroDefineE in self.KuromaguroDefinePak.ApplicationXip3pakDefineEntries:
            KuromaguroDefineName = KuromaguroDefineE.ApplicationXip3pakDefineName.decode('latin1')
            if KuromaguroDefineName in self.KuromaguroDefineDropped:
                continue
            KuromaguroDefineTag = 'replaced' if KuromaguroDefineName in self.KuromaguroDefineReplaced else ''
            KuromaguroDefineOut.append((KuromaguroDefineName, KuromaguroDefineE.ApplicationXip3pakDefineUs, KuromaguroDefineE.ApplicationXip3pakDefineCs, KuromaguroDefineE.ApplicationXip3pakDefineCrc, KuromaguroDefineTag))
        for KuromaguroDefineName, KuromaguroDefineData in self.KuromaguroDefineAdded:
            KuromaguroDefineOut.append((KuromaguroDefineName, len(KuromaguroDefineData), 0, 0, 'added'))
        return KuromaguroDefineOut
    def KuromaguroDoHas(self, KuromaguroDefineName):
        return any((KuromaguroDefineR[0] == KuromaguroDefineName for KuromaguroDefineR in self.KuromaguroDoRows()))
    def KuromaguroDoPlain(self, KuromaguroDefineName):
        if KuromaguroDefineName in self.KuromaguroDefineReplaced:
            return self.KuromaguroDefineReplaced[KuromaguroDefineName]
        for KuromaguroDefineN, KuromaguroDefineData in self.KuromaguroDefineAdded:
            if KuromaguroDefineN == KuromaguroDefineName:
                return KuromaguroDefineData
        if KuromaguroDefineName not in self.KuromaguroDefineCache:
            self.KuromaguroDefineCache[KuromaguroDefineName] = self.KuromaguroDefinePak.KuromaguroDoPlain(self.KuromaguroDefinePak.ApplicationXip3pakDoFind(KuromaguroDefineName))
        return self.KuromaguroDefineCache[KuromaguroDefineName]
    def KuromaguroDoReplace(self, KuromaguroDefineName, KuromaguroDefineData):
        if any((KuromaguroDefineN == KuromaguroDefineName for KuromaguroDefineN, KuromaguroDefine_ in self.KuromaguroDefineAdded)):
            self.KuromaguroDefineAdded = [(KuromaguroDefineN, KuromaguroDefineData if KuromaguroDefineN == KuromaguroDefineName else KuromaguroDefineD) for KuromaguroDefineN, KuromaguroDefineD in self.KuromaguroDefineAdded]
        else:
            self.KuromaguroDefineReplaced[KuromaguroDefineName] = KuromaguroDefineData
        self.KuromaguroDefineCache.pop(KuromaguroDefineName, None)
    def KuromaguroDoAdd(self, KuromaguroDefineName, KuromaguroDefineData):
        KuromaguroDefineName = KuromaguroDefineName.replace('/', '\\')
        if any((KuromaguroDefineN == KuromaguroDefineName for KuromaguroDefineN, KuromaguroDefine_ in self.KuromaguroDefineAdded)):
            self.KuromaguroDefineAdded = [(KuromaguroDefineN, KuromaguroDefineData if KuromaguroDefineN == KuromaguroDefineName else KuromaguroDefineD) for KuromaguroDefineN, KuromaguroDefineD in self.KuromaguroDefineAdded]
            return
        self.KuromaguroDefineAdded.append((KuromaguroDefineName, KuromaguroDefineData))
        if KuromaguroDefineName in self.KuromaguroDefineDropped:
            self.KuromaguroDefineDropped.discard(KuromaguroDefineName)
    def KuromaguroDoDelete(self, KuromaguroDefineName):
        if any((KuromaguroDefineN == KuromaguroDefineName for KuromaguroDefineN, KuromaguroDefine_ in self.KuromaguroDefineAdded)):
            self.KuromaguroDefineAdded = [(KuromaguroDefineN, KuromaguroDefineD) for KuromaguroDefineN, KuromaguroDefineD in self.KuromaguroDefineAdded if KuromaguroDefineN != KuromaguroDefineName]
        else:
            self.KuromaguroDefineDropped.add(KuromaguroDefineName)
        self.KuromaguroDefineReplaced.pop(KuromaguroDefineName, None)
        self.KuromaguroDefineCache.pop(KuromaguroDefineName, None)
    def KuromaguroDoExtractAll(self, KuromaguroDefineRoot, KuromaguroDefineProgress):
        KuromaguroDefineRows = self.KuromaguroDoRows()
        KuromaguroDefineTotal = len(KuromaguroDefineRows)
        for KuromaguroDefineI, KuromaguroDefineRow in enumerate(KuromaguroDefineRows):
            KuromaguroDefineName = KuromaguroDefineRow[0]
            KuromaguroDefineProgress(KuromaguroDefineI, KuromaguroDefineTotal, KuromaguroDefineName)
            KuromaguroDefineData = self.KuromaguroDoPlain(KuromaguroDefineName)
            KuromaguroDefineDst = os.path.join(KuromaguroDefineRoot, KuromaguroDefineName.replace('\\', os.sep))
            KuromaguroDefineParent = os.path.dirname(KuromaguroDefineDst)
            if KuromaguroDefineParent:
                os.makedirs(KuromaguroDefineParent, exist_ok=True)
            with open(KuromaguroDefineDst, 'wb') as KuromaguroDefineF:
                KuromaguroDefineF.write(KuromaguroDefineData)
        KuromaguroDefineProgress(KuromaguroDefineTotal, KuromaguroDefineTotal, '')
    def KuromaguroDoExtractOne(self, KuromaguroDefineName, KuromaguroDefineRoot):
        KuromaguroDefineData = self.KuromaguroDoPlain(KuromaguroDefineName)
        KuromaguroDefineDst = os.path.join(KuromaguroDefineRoot, os.path.basename(KuromaguroDefineName.replace('\\', os.sep)))
        with open(KuromaguroDefineDst, 'wb') as KuromaguroDefineF:
            KuromaguroDefineF.write(KuromaguroDefineData)
        return KuromaguroDefineDst
    def KuromaguroDoSave(self, KuromaguroDefineOut, KuromaguroDefineProgress):
        KuromaguroDefineBlob = self.KuromaguroDefinePak.ApplicationXip3pakDoBuild(ApplicationXip3pakDefineContents=self.KuromaguroDefineReplaced, ApplicationXip3pakDefineExtra=self.KuromaguroDefineAdded, ApplicationXip3pakDefineDrop=sorted(self.KuromaguroDefineDropped), ApplicationXip3pakDefineProgress=KuromaguroDefineProgress)
        KuromaguroDefineTmp = KuromaguroDefineOut + '.tmp'
        with open(KuromaguroDefineTmp, 'wb') as KuromaguroDefineF:
            KuromaguroDefineF.write(KuromaguroDefineBlob)
        os.replace(KuromaguroDefineTmp, KuromaguroDefineOut)
        return len(KuromaguroDefineBlob)
class App(object):
    def __init__(self, KuromaguroDefineRoot, KuromaguroDefinePath=None):
        self.KuromaguroDefineRoot = KuromaguroDefineRoot
        self.KuromaguroDefineModel = PakModel()
        self.KuromaguroDoRows = []
        self.KuromaguroDefineBusy = False
        self.KuromaguroDefineQueue = None
        KuromaguroDefineRoot.title(KuromaguroDefineAPP)
        KuromaguroDefineRoot.configure(bg=KuromaguroDefineFACE)
        KuromaguroDefineRoot.geometry('900x540')
        KuromaguroDefineRoot.minsize(660, 400)
        KuromaguroDefineRoot.protocol('WM_DELETE_WINDOW', self.KuromaguroDoOnQuit)
        self.KuromaguroDoMenu()
        self.KuromaguroDoToolbar()
        self.KuromaguroDoBody()
        self.KuromaguroDoStatus()
        self.KuromaguroDoRefresh()
        if KuromaguroDefinePath:
            self.KuromaguroDoOpenPath(KuromaguroDefinePath)
    def KuromaguroDoMenu(self):
        KuromaguroDefineBar = tk.Menu(self.KuromaguroDefineRoot)
        KuromaguroDefineM = tk.Menu(KuromaguroDefineBar, tearoff=0)
        KuromaguroDefineM.add_command(label='Open pak...', command=self.KuromaguroDoOnOpen, accelerator='Ctrl+O')
        KuromaguroDefineM.add_command(label='Save as...', command=self.KuromaguroDoOnSave, accelerator='Ctrl+S')
        KuromaguroDefineM.add_separator()
        KuromaguroDefineM.add_command(label='Extract all...', command=self.KuromaguroDoOnExtractAll)
        KuromaguroDefineM.add_command(label='Extract selection...', command=self.KuromaguroDoOnExtractOne)
        KuromaguroDefineM.add_separator()
        KuromaguroDefineM.add_command(label='Exit', command=self.KuromaguroDoOnQuit)
        KuromaguroDefineBar.add_cascade(label='File', menu=KuromaguroDefineM)
        KuromaguroDefineM2 = tk.Menu(KuromaguroDefineBar, tearoff=0)
        KuromaguroDefineM2.add_command(label='Replace from file...', command=self.KuromaguroDoOnReplace)
        KuromaguroDefineM2.add_command(label='Add files...', command=self.KuromaguroDoOnAdd)
        KuromaguroDefineM2.add_command(label='Delete entry', command=self.KuromaguroDoOnDelete, accelerator='Del')
        KuromaguroDefineM2.add_separator()
        KuromaguroDefineM2.add_command(label='Revert pak', command=self.KuromaguroDoOnRevert)
        KuromaguroDefineBar.add_cascade(label='Entry', menu=KuromaguroDefineM2)
        KuromaguroDefineM3 = tk.Menu(KuromaguroDefineBar, tearoff=0)
        KuromaguroDefineM3.add_command(label='About', command=self.KuromaguroDoOnAbout)
        KuromaguroDefineBar.add_cascade(label='Help', menu=KuromaguroDefineM3)
        self.KuromaguroDefineRoot.config(menu=KuromaguroDefineBar)
        self.KuromaguroDefineRoot.bind('<Control-o>', lambda KuromaguroDefineE: self.KuromaguroDoOnOpen())
        self.KuromaguroDefineRoot.bind('<Control-s>', lambda KuromaguroDefineE: self.KuromaguroDoOnSave())
        self.KuromaguroDefineRoot.bind('<Delete>', lambda KuromaguroDefineE: self.KuromaguroDoOnDelete())
    def KuromaguroDoButton(self, KuromaguroDefineParent, KuromaguroDefineText, KuromaguroDefineCommand, KuromaguroDefineWidth=None):
        KuromaguroDefineB = tk.Button(KuromaguroDefineParent, text=KuromaguroDefineText, command=KuromaguroDefineCommand, font=KuromaguroDefineFONT, bg=KuromaguroDefineFACE, relief='raised', bd=2, padx=6, pady=1, activebackground=KuromaguroDefineFACE, takefocus=0)
        if KuromaguroDefineWidth:
            KuromaguroDefineB.config(width=KuromaguroDefineWidth)
        return KuromaguroDefineB
    def KuromaguroDoToolbar(self):
        KuromaguroDefineBar = tk.Frame(self.KuromaguroDefineRoot, bg=KuromaguroDefineFACE)
        KuromaguroDefineBar.pack(side='top', fill='x', padx=3, pady=(3, 0))
        self.KuromaguroDoButton(KuromaguroDefineBar, 'Open', self.KuromaguroDoOnOpen).pack(side='left', padx=1)
        self.KuromaguroDoButton(KuromaguroDefineBar, 'Save as...', self.KuromaguroDoOnSave).pack(side='left', padx=1)
        tk.Frame(KuromaguroDefineBar, bg=KuromaguroDefineDEEP, width=2, bd=0).pack(side='left', fill='y', padx=4)
        self.KuromaguroDoButton(KuromaguroDefineBar, 'Extract all', self.KuromaguroDoOnExtractAll).pack(side='left', padx=1)
        self.KuromaguroDoButton(KuromaguroDefineBar, 'Extract', self.KuromaguroDoOnExtractOne).pack(side='left', padx=1)
        tk.Frame(KuromaguroDefineBar, bg=KuromaguroDefineDEEP, width=2, bd=0).pack(side='left', fill='y', padx=4)
        self.KuromaguroDoButton(KuromaguroDefineBar, 'Replace', self.KuromaguroDoOnReplace).pack(side='left', padx=1)
        self.KuromaguroDoButton(KuromaguroDefineBar, 'Add', self.KuromaguroDoOnAdd).pack(side='left', padx=1)
        self.KuromaguroDoButton(KuromaguroDefineBar, 'Delete', self.KuromaguroDoOnDelete).pack(side='left', padx=1)
    def KuromaguroDoBody(self):
        KuromaguroDefineBody = tk.Frame(self.KuromaguroDefineRoot, bg=KuromaguroDefineFACE)
        KuromaguroDefineBody.pack(side='top', fill='both', expand=True, padx=3, pady=3)
        KuromaguroDefineWell = tk.Frame(KuromaguroDefineBody, bg=KuromaguroDefineLIGHT, bd=2, relief='sunken')
        KuromaguroDefineWell.pack(side='left', fill='both', expand=True)
        self.KuromaguroDefineList = tk.Listbox(KuromaguroDefineWell, font=KuromaguroDefineMONO, bg=KuromaguroDefineLIGHT, fg='black', bd=0, highlightthickness=0, activestyle='none', selectbackground=KuromaguroDefineNAVY, selectforeground='white', exportselection=False)
        KuromaguroDefineSb = tk.Scrollbar(KuromaguroDefineWell, orient='vertical', bg=KuromaguroDefineFACE, relief='raised', bd=1, command=self.KuromaguroDefineList.yview)
        self.KuromaguroDefineList.config(yscrollcommand=KuromaguroDefineSb.set)
        self.KuromaguroDefineList.pack(side='left', fill='both', expand=True)
        KuromaguroDefineSb.pack(side='right', fill='y')
        self.KuromaguroDefineList.bind('<<ListboxSelect>>', self.KuromaguroDoOnSelect)
        KuromaguroDefineSide = tk.Frame(KuromaguroDefineBody, bg=KuromaguroDefineFACE, bd=2, relief='groove', width=250)
        KuromaguroDefineSide.pack(side='right', fill='y', padx=(3, 0))
        KuromaguroDefineSide.pack_propagate(False)
        tk.Label(KuromaguroDefineSide, text='Entry', font=KuromaguroDefineFONT, bg=KuromaguroDefineFACE, anchor='w').pack(side='top', fill='x', padx=3, pady=(4, 0))
        KuromaguroDefineBox = tk.Frame(KuromaguroDefineSide, bg=KuromaguroDefineLIGHT, bd=2, relief='sunken')
        KuromaguroDefineBox.pack(side='top', fill='both', expand=True, padx=3, pady=3)
        self.KuromaguroDefineDetail = tk.Label(KuromaguroDefineBox, text='(no selection)', font=KuromaguroDefineSMALL, bg=KuromaguroDefineLIGHT, justify='left', anchor='nw', wraplength=228)
        self.KuromaguroDefineDetail.pack(side='top', fill='both', expand=True, padx=3, pady=3)
        tk.Label(KuromaguroDefineSide, text='Pak header', font=KuromaguroDefineFONT, bg=KuromaguroDefineFACE, anchor='w').pack(side='top', fill='x', padx=3)
        KuromaguroDefineBox2 = tk.Frame(KuromaguroDefineSide, bg=KuromaguroDefineLIGHT, bd=2, relief='sunken')
        KuromaguroDefineBox2.pack(side='top', fill='x', padx=3, pady=(3, 4))
        self.KuromaguroDefineHeadinfo = tk.Label(KuromaguroDefineBox2, text='-', font=KuromaguroDefineSMALL, bg=KuromaguroDefineLIGHT, justify='left', anchor='nw', wraplength=228)
        self.KuromaguroDefineHeadinfo.pack(side='top', fill='x', padx=3, pady=3)
    def KuromaguroDoStatus(self):
        KuromaguroDefineBar = tk.Frame(self.KuromaguroDefineRoot, bg=KuromaguroDefineFACE)
        KuromaguroDefineBar.pack(side='bottom', fill='x')
        self.KuromaguroDefineStatus = tk.Label(KuromaguroDefineBar, text='Ready', font=KuromaguroDefineSMALL, bg=KuromaguroDefineFACE, anchor='w', relief='sunken', bd=1, padx=4)
        self.KuromaguroDefineStatus.pack(side='left', fill='x', expand=True, padx=3, pady=2)
        KuromaguroDefineFrame = tk.Frame(KuromaguroDefineBar, bg=KuromaguroDefineFACE, relief='sunken', bd=1)
        KuromaguroDefineFrame.pack(side='right', padx=3, pady=2)
        self.KuromaguroDefinePbar = tk.Canvas(KuromaguroDefineFrame, width=150, height=12, bg=KuromaguroDefineLIGHT, highlightthickness=0, bd=0)
        self.KuromaguroDefinePbar.pack()
    def KuromaguroDoSetStatus(self, KuromaguroDefineText):
        self.KuromaguroDefineStatus.config(text=KuromaguroDefineText)
    def KuromaguroDoSetProgress(self, KuromaguroDefineFrac):
        KuromaguroDefineC = self.KuromaguroDefinePbar
        KuromaguroDefineC.delete('all')
        KuromaguroDefineW = KuromaguroDefineC.winfo_width() or 150
        KuromaguroDefineFilled = int(KuromaguroDefineW * max(0.0, min(1.0, KuromaguroDefineFrac)))
        KuromaguroDefineX = 1
        while KuromaguroDefineX < KuromaguroDefineFilled:
            KuromaguroDefineC.create_rectangle(KuromaguroDefineX, 2, min(KuromaguroDefineX + 6, KuromaguroDefineFilled), 10, fill=KuromaguroDefineNAVY, outline='')
            KuromaguroDefineX += 8
    def KuromaguroDoBusy(self, KuromaguroDefineOn):
        self.KuromaguroDefineBusy = KuromaguroDefineOn
        self.KuromaguroDefineRoot.config(cursor='watch' if KuromaguroDefineOn else '')
    def KuromaguroDoGui(self, KuromaguroDefineFn, *KuromaguroDefineA, **KuromaguroDefineKw):
        self.KuromaguroDefineRoot.after(0, lambda: KuromaguroDefineFn(*KuromaguroDefineA, **KuromaguroDefineKw))
    def KuromaguroDoRunBg(self, KuromaguroDefineWork, KuromaguroDefineDone):
        KuromaguroDefineQ = queue.Queue()
        self.KuromaguroDoBusy(True)
        def KuromaguroDefineProgress(KuromaguroDefineI, KuromaguroDefineTotal, KuromaguroDefineName=''):
            KuromaguroDefineQ.put(('progress', KuromaguroDefineI, max(1, KuromaguroDefineTotal), KuromaguroDefineName))
        def KuromaguroDefineRunner():
            try:
                KuromaguroDefineResult = KuromaguroDefineWork(KuromaguroDefineProgress)
                KuromaguroDefineQ.put(('done', KuromaguroDefineResult))
            except Exception as KuromaguroDefineEx:
                KuromaguroDefineQ.put(('error', KuromaguroDefineEx))
        threading.Thread(target=KuromaguroDefineRunner, daemon=True).start()
        def KuromaguroDefinePoll():
            try:
                while True:
                    KuromaguroDefineItem = KuromaguroDefineQ.get_nowait()
                    if KuromaguroDefineItem[0] == 'progress':
                        KuromaguroDefine_, KuromaguroDefineI, KuromaguroDefineTotal, KuromaguroDefineName = KuromaguroDefineItem
                        self.KuromaguroDoSetProgress(KuromaguroDefineI / KuromaguroDefineTotal)
                        if KuromaguroDefineName:
                            self.KuromaguroDoSetStatus('%d/%d  %s' % (KuromaguroDefineI, KuromaguroDefineTotal, KuromaguroDefineName))
                    elif KuromaguroDefineItem[0] == 'done':
                        self.KuromaguroDoBusy(False)
                        self.KuromaguroDoSetProgress(0)
                        KuromaguroDefineDone(KuromaguroDefineItem[1])
                        return
                    else:
                        self.KuromaguroDoBusy(False)
                        self.KuromaguroDoSetProgress(0)
                        messagebox.showerror(KuromaguroDefineAPP, '%s' % KuromaguroDefineItem[1])
                        self.KuromaguroDoSetStatus('Failed')
                        return
            except queue.Empty:
                pass
            self.KuromaguroDefineRoot.after(60, KuromaguroDefinePoll)
        self.KuromaguroDefineRoot.after(60, KuromaguroDefinePoll)
    def KuromaguroDoSelection(self):
        KuromaguroDefineSel = self.KuromaguroDefineList.curselection()
        if not KuromaguroDefineSel:
            return None
        return self.KuromaguroDoRows[KuromaguroDefineSel[0]][0]
    def KuromaguroDoRefresh(self):
        KuromaguroDefineSel = self.KuromaguroDoSelection()
        self.KuromaguroDefineList.delete(0, 'end')
        self.KuromaguroDoRows = self.KuromaguroDefineModel.KuromaguroDoRows()
        for KuromaguroDefineName, KuromaguroDefineUs, KuromaguroDefineCs, KuromaguroDefineCrc, KuromaguroDefineTag in self.KuromaguroDoRows:
            KuromaguroDefineMark = {'added': ' + ', 'replaced': ' * '}.get(KuromaguroDefineTag, '   ')
            self.KuromaguroDefineList.insert('end', '%s%-50s %9d %9d' % (KuromaguroDefineMark, KuromaguroDefineName[-50:], KuromaguroDefineUs, KuromaguroDefineCs))
        if self.KuromaguroDefineModel.KuromaguroDefinePak:
            KuromaguroDefineN = len(self.KuromaguroDoRows)
            self.KuromaguroDefineRoot.title('%s - %s%s' % (KuromaguroDefineAPP, os.path.basename(self.KuromaguroDefineModel.KuromaguroDefinePath), ' *' if self.KuromaguroDefineModel.KuromaguroDoDirty else ''))
            self.KuromaguroDoSetStatus('%s: %d entries, %d bytes%s' % (os.path.basename(self.KuromaguroDefineModel.KuromaguroDefinePath), KuromaguroDefineN, len(self.KuromaguroDefineModel.KuromaguroDefinePak.ApplicationXip3pakDefineData), '  (unsaved changes)' if self.KuromaguroDefineModel.KuromaguroDoDirty else ''))
            KuromaguroDefineH = self.KuromaguroDefineModel.KuromaguroDoHeader()
            if KuromaguroDefineH:
                self.KuromaguroDefineHeadinfo.config(text='count %d\ndir start 0x%x\nversion %s\nflags %s' % (KuromaguroDefineH['count'], KuromaguroDefineH['dir_start'], KuromaguroDefineH['version'].hex(), KuromaguroDefineH['flags'].hex()))
            else:
                self.KuromaguroDefineHeadinfo.config(text='header does not validate')
        else:
            self.KuromaguroDoSetStatus('Ready')
            self.KuromaguroDefineHeadinfo.config(text='-')
        if KuromaguroDefineSel:
            for KuromaguroDefineI, KuromaguroDefineRow in enumerate(self.KuromaguroDoRows):
                if KuromaguroDefineRow[0] == KuromaguroDefineSel:
                    self.KuromaguroDefineList.selection_set(KuromaguroDefineI)
                    self.KuromaguroDefineList.see(KuromaguroDefineI)
                    break
        self.KuromaguroDoOnSelect()
    def KuromaguroDoOnOpen(self):
        if self.KuromaguroDefineBusy:
            return
        KuromaguroDefinePath = filedialog.askopenfilename(parent=self.KuromaguroDefineRoot, title='Open pak', filetypes=[('XIP3 pak', '*.pak'), ('All files', '*.*')])
        if KuromaguroDefinePath:
            self.KuromaguroDoOpenPath(KuromaguroDefinePath)
    def KuromaguroDoOpenPath(self, KuromaguroDefinePath):
        def KuromaguroDefineWork(KuromaguroDefineProgress):
            KuromaguroDefineProgress(0, 1, 'parsing %s' % os.path.basename(KuromaguroDefinePath))
            return self.KuromaguroDefineModel.KuromaguroDoOpen(KuromaguroDefinePath)
        def KuromaguroDefineDone(KuromaguroDefine_):
            self.KuromaguroDoRefresh()
        self.KuromaguroDoRunBg(KuromaguroDefineWork, KuromaguroDefineDone)
    def KuromaguroDoOnRevert(self):
        if not self.KuromaguroDefineModel.KuromaguroDefinePak:
            return
        if self.KuromaguroDefineModel.KuromaguroDoDirty and (not messagebox.askyesno(KuromaguroDefineAPP, 'Discard unsaved changes?', parent=self.KuromaguroDefineRoot)):
            return
        KuromaguroDefinePath = self.KuromaguroDefineModel.KuromaguroDefinePath
        self.KuromaguroDoOpenPath(KuromaguroDefinePath)
    def KuromaguroDoOnSave(self):
        if not self.KuromaguroDefineModel.KuromaguroDefinePak or self.KuromaguroDefineBusy:
            return
        KuromaguroDefineOut = filedialog.asksaveasfilename(parent=self.KuromaguroDefineRoot, title='Save pak as', defaultextension='.pak', initialfile=os.path.basename(self.KuromaguroDefineModel.KuromaguroDefinePath), filetypes=[('XIP3 pak', '*.pak'), ('All files', '*.*')])
        if not KuromaguroDefineOut:
            return
        if os.path.abspath(KuromaguroDefineOut) == os.path.abspath(self.KuromaguroDefineModel.KuromaguroDefinePath):
            if not messagebox.askyesno(KuromaguroDefineAPP, 'Overwrite the pak you opened?', parent=self.KuromaguroDefineRoot):
                return
        def KuromaguroDefineWork(KuromaguroDefineProgress):
            return self.KuromaguroDefineModel.KuromaguroDoSave(KuromaguroDefineOut, KuromaguroDefineProgress)
        def KuromaguroDefineDone(KuromaguroDefineSize):
            self.KuromaguroDoSetStatus('saved %s (%d bytes)' % (os.path.basename(KuromaguroDefineOut), KuromaguroDefineSize))
            self.KuromaguroDefineModel.KuromaguroDoOpen(KuromaguroDefineOut)
            self.KuromaguroDoRefresh()
            messagebox.showinfo(KuromaguroDefineAPP, 'Saved %s\n%d bytes, %d entries.' % (KuromaguroDefineOut, KuromaguroDefineSize, len(self.KuromaguroDoRows)), parent=self.KuromaguroDefineRoot)
        self.KuromaguroDoRunBg(KuromaguroDefineWork, KuromaguroDefineDone)
    def KuromaguroDoOnExtractAll(self):
        if not self.KuromaguroDefineModel.KuromaguroDefinePak or self.KuromaguroDefineBusy:
            return
        KuromaguroDefineRoot = filedialog.askdirectory(parent=self.KuromaguroDefineRoot, title='Extract to folder')
        if not KuromaguroDefineRoot:
            return
        def KuromaguroDefineWork(KuromaguroDefineProgress):
            self.KuromaguroDefineModel.KuromaguroDoExtractAll(KuromaguroDefineRoot, KuromaguroDefineProgress)
            return len(self.KuromaguroDoRows)
        def KuromaguroDefineDone(KuromaguroDefineN):
            self.KuromaguroDoSetStatus('extracted %d entries to %s' % (KuromaguroDefineN, KuromaguroDefineRoot))
            messagebox.showinfo(KuromaguroDefineAPP, 'Extracted %d entries to\n%s' % (KuromaguroDefineN, KuromaguroDefineRoot), parent=self.KuromaguroDefineRoot)
        self.KuromaguroDoRunBg(KuromaguroDefineWork, KuromaguroDefineDone)
    def KuromaguroDoOnExtractOne(self):
        KuromaguroDefineName = self.KuromaguroDoSelection()
        if not KuromaguroDefineName or not self.KuromaguroDefineModel.KuromaguroDefinePak or self.KuromaguroDefineBusy:
            return
        KuromaguroDefineRoot = filedialog.askdirectory(parent=self.KuromaguroDefineRoot, title='Extract entry to folder')
        if not KuromaguroDefineRoot:
            return
        def KuromaguroDefineWork(KuromaguroDefineProgress):
            KuromaguroDefineProgress(0, 1, KuromaguroDefineName)
            return self.KuromaguroDefineModel.KuromaguroDoExtractOne(KuromaguroDefineName, KuromaguroDefineRoot)
        def KuromaguroDefineDone(KuromaguroDefineDst):
            self.KuromaguroDoSetStatus('wrote %s' % KuromaguroDefineDst)
        self.KuromaguroDoRunBg(KuromaguroDefineWork, KuromaguroDefineDone)
    def KuromaguroDoOnReplace(self):
        KuromaguroDefineName = self.KuromaguroDoSelection()
        if not KuromaguroDefineName or not self.KuromaguroDefineModel.KuromaguroDefinePak or self.KuromaguroDefineBusy:
            return
        KuromaguroDefinePath = filedialog.askopenfilename(parent=self.KuromaguroDefineRoot, title='Replace %s with' % KuromaguroDefineName, filetypes=[('All files', '*.*')])
        if not KuromaguroDefinePath:
            return
        try:
            with open(KuromaguroDefinePath, 'rb') as KuromaguroDefineF:
                KuromaguroDefineData = KuromaguroDefineF.read()
        except OSError as KuromaguroDefineEx:
            messagebox.showerror(KuromaguroDefineAPP, str(KuromaguroDefineEx), parent=self.KuromaguroDefineRoot)
            return
        self.KuromaguroDefineModel.KuromaguroDoReplace(KuromaguroDefineName, KuromaguroDefineData)
        self.KuromaguroDoRefresh()
        self.KuromaguroDoSetStatus('replaced %s with %s (%d bytes)' % (KuromaguroDefineName, os.path.basename(KuromaguroDefinePath), len(KuromaguroDefineData)))
    def KuromaguroDoOnAdd(self):
        if not self.KuromaguroDefineModel.KuromaguroDefinePak or self.KuromaguroDefineBusy:
            return
        KuromaguroDefinePaths = filedialog.askopenfilenames(parent=self.KuromaguroDefineRoot, title='Add files', filetypes=[('All files', '*.*')])
        if not KuromaguroDefinePaths:
            return
        KuromaguroDefinePrefix = simpledialog.askstring(KuromaguroDefineAPP, 'Pak path for the added file(s).\nUse backslashes like the existing entries, leave empty to keep just the file name.', parent=self.KuromaguroDefineRoot, initialvalue='')
        KuromaguroDefineCount = 0
        for KuromaguroDefinePath in KuromaguroDefinePaths:
            KuromaguroDefineBase = os.path.basename(KuromaguroDefinePath)
            KuromaguroDefineTarget = KuromaguroDefinePrefix.strip().rstrip('\\') + '\\' + KuromaguroDefineBase if KuromaguroDefinePrefix and KuromaguroDefinePrefix.strip() else KuromaguroDefineBase
            try:
                with open(KuromaguroDefinePath, 'rb') as KuromaguroDefineF:
                    self.KuromaguroDefineModel.KuromaguroDoAdd(KuromaguroDefineTarget, KuromaguroDefineF.read())
                KuromaguroDefineCount += 1
            except OSError as KuromaguroDefineEx:
                messagebox.showerror(KuromaguroDefineAPP, str(KuromaguroDefineEx), parent=self.KuromaguroDefineRoot)
        self.KuromaguroDoRefresh()
        self.KuromaguroDoSetStatus('added %d file(s)' % KuromaguroDefineCount)
    def KuromaguroDoOnDelete(self):
        KuromaguroDefineName = self.KuromaguroDoSelection()
        if not KuromaguroDefineName or not self.KuromaguroDefineModel.KuromaguroDefinePak or self.KuromaguroDefineBusy:
            return
        if not messagebox.askyesno(KuromaguroDefineAPP, 'Delete this entry from the pak?\n\n%s' % KuromaguroDefineName, parent=self.KuromaguroDefineRoot):
            return
        self.KuromaguroDefineModel.KuromaguroDoDelete(KuromaguroDefineName)
        self.KuromaguroDoRefresh()
        self.KuromaguroDoSetStatus('deleted %s' % KuromaguroDefineName)
    def KuromaguroDoOnSelect(self, KuromaguroDefineEvent=None):
        KuromaguroDefineName = self.KuromaguroDoSelection()
        if not KuromaguroDefineName:
            self.KuromaguroDefineDetail.config(text='(no selection)')
            return
        for KuromaguroDefineRow in self.KuromaguroDoRows:
            if KuromaguroDefineRow[0] == KuromaguroDefineName:
                KuromaguroDefine_, KuromaguroDefineUs, KuromaguroDefineCs, KuromaguroDefineCrc, KuromaguroDefineTag = KuromaguroDefineRow
                break
        else:
            return
        KuromaguroDefineState = KuromaguroDefineTag or 'original'
        KuromaguroDefineLines = [KuromaguroDefineName, '', 'actual size %d' % KuromaguroDefineUs, 'stored size %d' % KuromaguroDefineCs, 'crc32       %08x' % KuromaguroDefineCrc if KuromaguroDefineCrc else 'crc32       (new)', 'state       %s' % KuromaguroDefineState]
        self.KuromaguroDefineDetail.config(text='\n'.join(KuromaguroDefineLines))
    def KuromaguroDoOnQuit(self):
        if self.KuromaguroDefineModel.KuromaguroDoDirty:
            if not messagebox.askyesno(KuromaguroDefineAPP, 'You have unsaved changes. Quit anyway?', parent=self.KuromaguroDefineRoot):
                return
        self.KuromaguroDefineRoot.destroy()
    def KuromaguroDoOnAbout(self):
        messagebox.showinfo('About', 'KuroMaguro Tool\nMade by illyrain\nVersion Rl1.0', parent=self.KuromaguroDefineRoot)
def KuromaguroDoSelftest(KuromaguroDefinePath):
    KuromaguroDefineM = PakModel()
    KuromaguroDefinePak = KuromaguroDefineM.KuromaguroDoOpen(KuromaguroDefinePath)
    print('opened %s: %d entries, %d bytes' % (KuromaguroDefinePath, len(KuromaguroDefinePak.ApplicationXip3pakDefineEntries), len(KuromaguroDefinePak.ApplicationXip3pakDefineData)))
    KuromaguroDefineH = KuromaguroDefineM.KuromaguroDoHeader()
    print('header:', KuromaguroDefineH)
    KuromaguroDefineFirst = KuromaguroDefinePak.ApplicationXip3pakDefineEntries[0].ApplicationXip3pakDefineName.decode('latin1')
    KuromaguroDefineKeep = KuromaguroDefinePak.ApplicationXip3pakDefineEntries[-1].ApplicationXip3pakDefineName.decode('latin1')
    print('first entry:', KuromaguroDefineFirst, 'last:', KuromaguroDefineKeep)
    KuromaguroDefineM.KuromaguroDoAdd('Test\\added.txt', b'kuromaguro\n')
    KuromaguroDefineM.KuromaguroDoDelete(KuromaguroDefineFirst)
    KuromaguroDefineRows = KuromaguroDefineM.KuromaguroDoRows()
    print('after edits: %d rows (dirty=%s)' % (len(KuromaguroDefineRows), KuromaguroDefineM.KuromaguroDoDirty))
    KuromaguroDefineOut = os.path.join(tempfile.mkdtemp(), 'out.pak')
    KuromaguroDefineSize = KuromaguroDefineM.KuromaguroDoSave(KuromaguroDefineOut, lambda *KuromaguroDefineA: None)
    print('saved %s: %d bytes' % (KuromaguroDefineOut, KuromaguroDefineSize))
    KuromaguroDefineM2 = PakModel()
    KuromaguroDefineP2 = KuromaguroDefineM2.KuromaguroDoOpen(KuromaguroDefineOut)
    KuromaguroDefineNames = [KuromaguroDefineE.ApplicationXip3pakDefineName.decode('latin1') for KuromaguroDefineE in KuromaguroDefineP2.ApplicationXip3pakDefineEntries]
    print('reloaded: %d entries deleted %s added %s' % (len(KuromaguroDefineNames), KuromaguroDefineFirst not in KuromaguroDefineNames, 'Test\\added.txt' in KuromaguroDefineNames))
    print('header after save:', KuromaguroDefineM2.KuromaguroDoHeader())
    print('last entry data identical:', KuromaguroDefineM2.KuromaguroDoPlain(KuromaguroDefineKeep) == KuromaguroDefineM.KuromaguroDoPlain(KuromaguroDefineKeep))
    return 0
def KuromaguroDoMain():
    KuromaguroDefineArgs = [KuromaguroDefineA for KuromaguroDefineA in sys.argv[1:]]
    if KuromaguroDefineArgs and KuromaguroDefineArgs[0] == '--selftest':
        if len(KuromaguroDefineArgs) < 2:
            print('usage: kuromaguro.py --selftest some.pak')
            return 2
        return KuromaguroDoSelftest(KuromaguroDefineArgs[1])
    KuromaguroDefineRoot = tk.Tk()
    App(KuromaguroDefineRoot, KuromaguroDefineArgs[0] if KuromaguroDefineArgs else None)
    KuromaguroDefineRoot.mainloop()
    return 0
if __name__ == '__main__':
    sys.exit(KuromaguroDoMain())
