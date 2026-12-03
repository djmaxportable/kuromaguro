import os, struct, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lzenc, xip3dir
ApplicationXip3pakDefineREC = xip3dir.ApplicationXip3dirDefineREC
ApplicationXip3pakDefineFOOTER = 24
ApplicationXip3pakDefineNAMEOFF = 16
ApplicationXip3pakDefineNAMELEN = 128
ApplicationXip3pakDefineDefaultKey = 5
ApplicationXip3pakDefineDefaultMaterial = b'\x27\x1b\xe2\x9d\x4d\x5c\x61\x04'
class Entry(object):
    def __init__(self, ApplicationXip3pakDefineName, ApplicationXip3pakDefineRec, ApplicationXip3pakDefineBlock, ApplicationXip3pakDefineGap, ApplicationXip3pakDefineKey, ApplicationXip3pakDefineMaterial, ApplicationXip3pakDefineOff):
        self.ApplicationXip3pakDefineName = bytes(ApplicationXip3pakDefineName)
        self.ApplicationXip3pakDefineOff = ApplicationXip3pakDefineOff
        self.ApplicationXip3pakDefineKey = ApplicationXip3pakDefineKey
        self.ApplicationXip3pakDefineCs = struct.unpack_from('<I', ApplicationXip3pakDefineRec, 0)[0]
        self.ApplicationXip3pakDefineUs = struct.unpack_from('<I', ApplicationXip3pakDefineRec, 4)[0]
        self.ApplicationXip3pakDefineMaterial = bytes(ApplicationXip3pakDefineMaterial)
        self.ApplicationXip3pakDefineCrc = struct.unpack_from('<I', ApplicationXip3pakDefineRec, 144)[0]
        self.ApplicationXip3pakDefineMeta = struct.unpack_from('<I', ApplicationXip3pakDefineRec, 148)[0]
        self.ApplicationXip3pakDefineBlock = bytes(ApplicationXip3pakDefineBlock)
        self.ApplicationXip3pakDefineGap = bytes(ApplicationXip3pakDefineGap)
    def __repr__(self):
        return '<Entry %s cs=%d us=%d>' % (self.ApplicationXip3pakDefineName.decode('latin1'), self.ApplicationXip3pakDefineCs, self.ApplicationXip3pakDefineUs)
class Pak(object):
    def __init__(self, ApplicationXip3pakDefinePath):
        self.KuromaguroDefinePath = ApplicationXip3pakDefinePath
        self.ApplicationXip3pakDefineData = open(ApplicationXip3pakDefinePath, 'rb').read()
        self.ApplicationXip3pakDefineTab = xip3dir.ApplicationXip3dirDoLoadTable()
        self.ApplicationXip3pakDefinePad, self.ApplicationXip3pakDefineHead = xip3dir.ApplicationXip3dirDoHeader(self.ApplicationXip3pakDefineData)
        ApplicationXip3pakDefineRecs = xip3dir.ApplicationXip3dirDoWalk(self.ApplicationXip3pakDefineData, self.ApplicationXip3pakDefineTab)
        if len(ApplicationXip3pakDefineRecs) != self.ApplicationXip3pakDefineHead['count']:
            raise ValueError('%s: directory holds %d of %d records' % (ApplicationXip3pakDefinePath, len(ApplicationXip3pakDefineRecs), self.ApplicationXip3pakDefineHead['count']))
        self.ApplicationXip3pakDefineDirStart = self.ApplicationXip3pakDefineHead['dir_start']
        self.ApplicationXip3pakDefinePrefix = self.ApplicationXip3pakDefineData[:self.ApplicationXip3pakDefineDirStart]
        ApplicationXip3pakDefineTail = xip3dir.ApplicationXip3dirDoWalk.tail
        if ApplicationXip3pakDefineTail < 0 or ApplicationXip3pakDefineTail > xip3dir.ApplicationXip3dirDefineHEAD:
            raise ValueError('%s: directory ends %d bytes past the file' % (ApplicationXip3pakDefinePath, -ApplicationXip3pakDefineTail))
        self.ApplicationXip3pakDefineFooter = self.ApplicationXip3pakDefineData[len(self.ApplicationXip3pakDefineData) - ApplicationXip3pakDefineTail:] if ApplicationXip3pakDefineTail else b''
        self.ApplicationXip3pakDefineEntries = []
        for ApplicationXip3pakDefineI, (ApplicationXip3pakDefineR, ApplicationXip3pakDefineKey, ApplicationXip3pakDefineS, ApplicationXip3pakDefineRec, ApplicationXip3pakDefineName) in enumerate(ApplicationXip3pakDefineRecs):
            ApplicationXip3pakDefineOff = struct.unpack_from('<I', ApplicationXip3pakDefineRec, 152)[0]
            ApplicationXip3pakDefineNxt = ApplicationXip3pakDefineRecs[ApplicationXip3pakDefineI + 1][0] if ApplicationXip3pakDefineI + 1 < len(ApplicationXip3pakDefineRecs) else len(self.ApplicationXip3pakDefineData) - ApplicationXip3pakDefineTail
            ApplicationXip3pakDefineCs = struct.unpack_from('<I', ApplicationXip3pakDefineRec, 0)[0]
            self.ApplicationXip3pakDefineEntries.append(Entry(ApplicationXip3pakDefineName, ApplicationXip3pakDefineRec, self.ApplicationXip3pakDefineData[ApplicationXip3pakDefineOff:ApplicationXip3pakDefineOff + ApplicationXip3pakDefineCs], self.ApplicationXip3pakDefineData[ApplicationXip3pakDefineOff + ApplicationXip3pakDefineCs:ApplicationXip3pakDefineNxt], ApplicationXip3pakDefineKey, self.ApplicationXip3pakDefineData[ApplicationXip3pakDefineR + 8:ApplicationXip3pakDefineR + 16], ApplicationXip3pakDefineOff))
    def ApplicationXip3pakDoFind(self, ApplicationXip3pakDefineName):
        ApplicationXip3pakDefineWant = ApplicationXip3pakDoNameBytes(ApplicationXip3pakDefineName)
        for ApplicationXip3pakDefineE in self.ApplicationXip3pakDefineEntries:
            if ApplicationXip3pakDefineE.ApplicationXip3pakDefineName.lower() == ApplicationXip3pakDefineWant.lower():
                return ApplicationXip3pakDefineE
        for ApplicationXip3pakDefineE in self.ApplicationXip3pakDefineEntries:
            if ApplicationXip3pakDefineE.ApplicationXip3pakDefineName.lower().endswith(ApplicationXip3pakDefineWant.lower()):
                return ApplicationXip3pakDefineE
        raise KeyError(ApplicationXip3pakDefineName)
    def ApplicationXip3pakDoPadPos(self):
        return xip3dir.ApplicationXip3dirDoPadPos(self.ApplicationXip3pakDefineData)
    def ApplicationXip3pakDoPadLen(self):
        return xip3dir.ApplicationXip3dirDoPadLen(self.ApplicationXip3pakDefineData)
    def KuromaguroDoPlain(self, ApplicationXip3pakDefineE):
        import lzdec, xip3head
        ApplicationXip3pakDefineBlk, ApplicationXip3pakDefineP = xip3head.ApplicationXip3headDoDecode(ApplicationXip3pakDefineE.ApplicationXip3pakDefineBlock, ApplicationXip3pakDefineE.ApplicationXip3pakDefineOff)
        return lzdec.ApplicationLzdecDoDecompress(ApplicationXip3pakDefineBlk, ApplicationXip3pakDefineP, len(ApplicationXip3pakDefineE.ApplicationXip3pakDefineBlock), max(ApplicationXip3pakDefineE.ApplicationXip3pakDefineUs, len(ApplicationXip3pakDefineE.ApplicationXip3pakDefineBlock)) + 4096)
    @staticmethod
    def ApplicationXip3pakDoPatchHeader(ApplicationXip3pakDefinePrefix, ApplicationXip3pakDefinePos, ApplicationXip3pakDefineLength):
        ApplicationXip3pakDefineB = bytearray(ApplicationXip3pakDefinePrefix)
        ApplicationXip3pakDefineB[4] = ApplicationXip3pakDefinePos & 255
        ApplicationXip3pakDefineB[6] = ApplicationXip3pakDefinePos >> 8 & 255
        ApplicationXip3pakDefineB[8] = ApplicationXip3pakDefinePos >> 16 & 255
        ApplicationXip3pakDefineB[11] = ApplicationXip3pakDefinePos >> 24 & 255
        ApplicationXip3pakDefineB[9] = ApplicationXip3pakDefineLength & 255
        ApplicationXip3pakDefineB[7] = ApplicationXip3pakDefineLength >> 8 & 255
        return bytes(ApplicationXip3pakDefineB)
    def ApplicationXip3pakDoMakeRecord(self, ApplicationXip3pakDefineR, ApplicationXip3pakDefineCs, ApplicationXip3pakDefineUs, ApplicationXip3pakDefineMaterial, ApplicationXip3pakDefineKey, ApplicationXip3pakDefineName, ApplicationXip3pakDefineCrc, ApplicationXip3pakDefineMeta, ApplicationXip3pakDefineIndex, ApplicationXip3pakDefineTotal=None):
        ApplicationXip3pakDefineRec = bytearray(ApplicationXip3pakDefineREC)
        struct.pack_into('<II', ApplicationXip3pakDefineRec, 0, ApplicationXip3pakDefineCs, ApplicationXip3pakDefineUs)
        ApplicationXip3pakDefineRec[8:16] = ApplicationXip3pakDefineMaterial
        ApplicationXip3pakDefineRec[ApplicationXip3pakDefineNAMEOFF:ApplicationXip3pakDefineNAMEOFF + len(ApplicationXip3pakDefineName)] = ApplicationXip3pakDefineName
        struct.pack_into('<I', ApplicationXip3pakDefineRec, 144, ApplicationXip3pakDefineCrc)
        struct.pack_into('<I', ApplicationXip3pakDefineRec, 148, ApplicationXip3pakDefineMeta)
        struct.pack_into('<I', ApplicationXip3pakDefineRec, 152, ApplicationXip3pakDefineR + ApplicationXip3pakDefineREC)
        ApplicationXip3pakDefineTotal = len(self.ApplicationXip3pakDefineEntries) if ApplicationXip3pakDefineTotal is None else ApplicationXip3pakDefineTotal
        ApplicationXip3pakDefineS = ApplicationXip3pakDefineTotal - ApplicationXip3pakDefineIndex - ApplicationXip3pakDefineR & 255
        for ApplicationXip3pakDefineK in range(ApplicationXip3pakDefineREC // 4):
            ApplicationXip3pakDefineO = 4 * ApplicationXip3pakDefineK
            if 8 <= ApplicationXip3pakDefineO < 16:
                continue
            ApplicationXip3pakDefineRec[ApplicationXip3pakDefineO] ^= ApplicationXip3pakDefineKey ^ self.ApplicationXip3pakDefineTab[ApplicationXip3pakDefineS + ApplicationXip3pakDefineR + ApplicationXip3pakDefineO & 255]
        return bytes(ApplicationXip3pakDefineRec)
    def ApplicationXip3pakDoBuild(self, ApplicationXip3pakDefineContents=None, ApplicationXip3pakDefineExtra=None, ApplicationXip3pakDefineDrop=(), ApplicationXip3pakDefineProgress=None):
        import xip3hdr
        ApplicationXip3pakDefineRepl = {}
        for ApplicationXip3pakDefineK, ApplicationXip3pakDefineV in (ApplicationXip3pakDefineContents or {}).items():
            ApplicationXip3pakDefineRepl[self.ApplicationXip3pakDoFind(ApplicationXip3pakDefineK)] = ApplicationXip3pakDefineV
        ApplicationXip3pakDefineGone = set((ApplicationXip3pakDoNameBytes(ApplicationXip3pakDefineN) for ApplicationXip3pakDefineN in ApplicationXip3pakDefineDrop))
        ApplicationXip3pakDefineEntries = [ApplicationXip3pakDefineE for ApplicationXip3pakDefineE in self.ApplicationXip3pakDefineEntries if ApplicationXip3pakDefineE.ApplicationXip3pakDefineName not in ApplicationXip3pakDefineGone]
        ApplicationXip3pakDefinePayload = {}
        ApplicationXip3pakDefineAdded = list(ApplicationXip3pakDefineExtra or [])
        if ApplicationXip3pakDefineAdded:
            ApplicationXip3pakDefineTmpl = ApplicationXip3pakDefineEntries[-1] if ApplicationXip3pakDefineEntries else None
            ApplicationXip3pakDefineKey = ApplicationXip3pakDefineTmpl.ApplicationXip3pakDefineKey if ApplicationXip3pakDefineTmpl else ApplicationXip3pakDefineDefaultKey
            ApplicationXip3pakDefineMaterial = ApplicationXip3pakDefineTmpl.ApplicationXip3pakDefineMaterial if ApplicationXip3pakDefineTmpl else ApplicationXip3pakDefineDefaultMaterial
            ApplicationXip3pakDefineMeta = ApplicationXip3pakDefineTmpl.ApplicationXip3pakDefineMeta if ApplicationXip3pakDefineTmpl else 0
            for ApplicationXip3pakDefineName, ApplicationXip3pakDefineData in ApplicationXip3pakDefineAdded:
                ApplicationXip3pakDefineName = ApplicationXip3pakDoNameBytes(ApplicationXip3pakDefineName)
                if len(ApplicationXip3pakDefineName) >= ApplicationXip3pakDefineNAMELEN:
                    raise ValueError('name too long: %r' % ApplicationXip3pakDefineName)
                ApplicationXip3pakDefineE = Entry(ApplicationXip3pakDefineName, b'\x00' * ApplicationXip3pakDefineREC, b'', b'', ApplicationXip3pakDefineKey, ApplicationXip3pakDefineMaterial, 0)
                ApplicationXip3pakDefineE.ApplicationXip3pakDefineMeta = ApplicationXip3pakDefineMeta
                ApplicationXip3pakDefineEntries.append(ApplicationXip3pakDefineE)
                ApplicationXip3pakDefinePayload[id(ApplicationXip3pakDefineE)] = ApplicationXip3pakDefineData
        ApplicationXip3pakDefineTotal = len(ApplicationXip3pakDefineEntries)
        ApplicationXip3pakDefineRehead = ApplicationXip3pakDefineTotal != len(self.ApplicationXip3pakDefineEntries)
        ApplicationXip3pakDefinePrefix = self.ApplicationXip3pakDefinePrefix
        if ApplicationXip3pakDefineRehead:
            ApplicationXip3pakDefineFlags = ApplicationXip3pakDefinePrefix[xip3hdr.ApplicationXip3hdrDefineHDR:-xip3hdr.ApplicationXip3hdrDefineTAIL]
            ApplicationXip3pakDefineGrow = ApplicationXip3pakDefineTotal - len(ApplicationXip3pakDefineFlags)
            if ApplicationXip3pakDefineGrow > 0:
                ApplicationXip3pakDefineFlags = b'\x00' * ApplicationXip3pakDefineGrow + ApplicationXip3pakDefineFlags
            elif ApplicationXip3pakDefineGrow < 0:
                ApplicationXip3pakDefineFlags = ApplicationXip3pakDefineFlags[-ApplicationXip3pakDefineGrow:]
            ApplicationXip3pakDefinePrefix = ApplicationXip3pakDefinePrefix[:xip3hdr.ApplicationXip3hdrDefineHDR] + ApplicationXip3pakDefineFlags + ApplicationXip3pakDefinePrefix[-xip3hdr.ApplicationXip3hdrDefineTAIL:]
        ApplicationXip3pakDefineOut = bytearray(ApplicationXip3pakDefinePrefix)
        ApplicationXip3pakDefineForce = bool(ApplicationXip3pakDefineRehead)
        ApplicationXip3pakDefinePadAt = None
        for ApplicationXip3pakDefineI, ApplicationXip3pakDefineE in enumerate(ApplicationXip3pakDefineEntries):
            ApplicationXip3pakDefineR = len(ApplicationXip3pakDefineOut)
            ApplicationXip3pakDefineNew = ApplicationXip3pakDefinePayload.get(id(ApplicationXip3pakDefineE)) if id(ApplicationXip3pakDefineE) in ApplicationXip3pakDefinePayload else ApplicationXip3pakDefineRepl.get(ApplicationXip3pakDefineE)
            ApplicationXip3pakDefineReuse = ApplicationXip3pakDefineNew is None and (not ApplicationXip3pakDefineForce) and (ApplicationXip3pakDefineR + ApplicationXip3pakDefineREC & 255 == ApplicationXip3pakDefineE.ApplicationXip3pakDefineOff & 255)
            if ApplicationXip3pakDefineReuse:
                ApplicationXip3pakDefineBlock, ApplicationXip3pakDefineCs, ApplicationXip3pakDefineUs, ApplicationXip3pakDefineCrc = (ApplicationXip3pakDefineE.ApplicationXip3pakDefineBlock, ApplicationXip3pakDefineE.ApplicationXip3pakDefineCs, ApplicationXip3pakDefineE.ApplicationXip3pakDefineUs, ApplicationXip3pakDefineE.ApplicationXip3pakDefineCrc)
            else:
                ApplicationXip3pakDefineData = ApplicationXip3pakDefineNew if ApplicationXip3pakDefineNew is not None else self.KuromaguroDoPlain(ApplicationXip3pakDefineE)
                if ApplicationXip3pakDefineProgress:
                    ApplicationXip3pakDefineProgress(ApplicationXip3pakDefineI, ApplicationXip3pakDefineTotal, ApplicationXip3pakDefineE.ApplicationXip3pakDefineName)
                ApplicationXip3pakDefineBlock = b'\x00' * 8 + lzenc.ApplicationLzencDoCompress(ApplicationXip3pakDefineData)
                ApplicationXip3pakDefineCs, ApplicationXip3pakDefineUs, ApplicationXip3pakDefineCrc = (len(ApplicationXip3pakDefineBlock), len(ApplicationXip3pakDefineData), zlib.crc32(ApplicationXip3pakDefineData) & 4294967295)
                if ApplicationXip3pakDefineCs != ApplicationXip3pakDefineE.ApplicationXip3pakDefineCs:
                    ApplicationXip3pakDefineForce = True
            if ApplicationXip3pakDefineE.ApplicationXip3pakDefineGap and ApplicationXip3pakDefinePadAt is None:
                ApplicationXip3pakDefinePadAt = ApplicationXip3pakDefineR + ApplicationXip3pakDefineREC + len(ApplicationXip3pakDefineBlock)
            ApplicationXip3pakDefineOut += self.ApplicationXip3pakDoMakeRecord(ApplicationXip3pakDefineR, ApplicationXip3pakDefineCs, ApplicationXip3pakDefineUs, ApplicationXip3pakDefineE.ApplicationXip3pakDefineMaterial, ApplicationXip3pakDefineE.ApplicationXip3pakDefineKey, ApplicationXip3pakDefineE.ApplicationXip3pakDefineName, ApplicationXip3pakDefineCrc, ApplicationXip3pakDefineE.ApplicationXip3pakDefineMeta, ApplicationXip3pakDefineI, ApplicationXip3pakDefineTotal)
            ApplicationXip3pakDefineOut += ApplicationXip3pakDefineBlock
            ApplicationXip3pakDefineOut += ApplicationXip3pakDefineE.ApplicationXip3pakDefineGap
        ApplicationXip3pakDefinePos = ApplicationXip3pakDefinePadAt if ApplicationXip3pakDefinePadAt is not None else len(ApplicationXip3pakDefineOut)
        if ApplicationXip3pakDefineRehead:
            ApplicationXip3pakDefineHead = xip3hdr.ApplicationXip3hdrDoEncode(ApplicationXip3pakDefineTotal, len(ApplicationXip3pakDefinePrefix))
            if ApplicationXip3pakDefinePadAt is None:
                ApplicationXip3pakDefineOut += ApplicationXip3pakDefineHead
                ApplicationXip3pakDefinePos = len(ApplicationXip3pakDefineOut) - xip3hdr.ApplicationXip3hdrDefineHDR
            else:
                ApplicationXip3pakDefineOut[ApplicationXip3pakDefinePadAt:ApplicationXip3pakDefinePadAt + xip3hdr.ApplicationXip3hdrDefineHDR] = ApplicationXip3pakDefineHead
                ApplicationXip3pakDefineOut += self.ApplicationXip3pakDefineFooter
            ApplicationXip3pakDefineOut[:len(ApplicationXip3pakDefinePrefix)] = self.ApplicationXip3pakDoPatchHeader(bytes(ApplicationXip3pakDefineOut[:len(ApplicationXip3pakDefinePrefix)]), ApplicationXip3pakDefinePos, xip3hdr.ApplicationXip3hdrDefineHDR)
        else:
            if ApplicationXip3pakDefinePos != self.ApplicationXip3pakDoPadPos():
                ApplicationXip3pakDefineOut[:len(ApplicationXip3pakDefinePrefix)] = self.ApplicationXip3pakDoPatchHeader(self.ApplicationXip3pakDefinePrefix, ApplicationXip3pakDefinePos, self.ApplicationXip3pakDoPadLen() or ApplicationXip3pakDefineFOOTER)
            ApplicationXip3pakDefineOut += self.ApplicationXip3pakDefineFooter
        return bytes(ApplicationXip3pakDefineOut)
def ApplicationXip3pakDoNameBytes(ApplicationXip3pakDefineName):
    if isinstance(ApplicationXip3pakDefineName, bytes):
        return ApplicationXip3pakDefineName
    ApplicationXip3pakDefineText = ApplicationXip3pakDefineName.replace('/', '\\')
    for ApplicationXip3pakDefineCodec in ('latin-1', 'cp949'):
        try:
            return ApplicationXip3pakDefineText.encode(ApplicationXip3pakDefineCodec)
        except UnicodeEncodeError:
            continue
    raise ValueError('name cannot be encoded: %r' % ApplicationXip3pakDefineName)
def ApplicationXip3pakDoExtractEntry(ApplicationXip3pakDefineBlob, ApplicationXip3pakDefineRec, ApplicationXip3pakDefineTab):
    import lzdec, xip3head
    ApplicationXip3pakDefineCs = struct.unpack_from('<I', ApplicationXip3pakDefineRec, 0)[0]
    ApplicationXip3pakDefineUs = struct.unpack_from('<I', ApplicationXip3pakDefineRec, 4)[0]
    ApplicationXip3pakDefineOff = struct.unpack_from('<I', ApplicationXip3pakDefineRec, 152)[0]
    ApplicationXip3pakDefineBlk, ApplicationXip3pakDefineP = xip3head.ApplicationXip3headDoDecode(ApplicationXip3pakDefineBlob[ApplicationXip3pakDefineOff:ApplicationXip3pakDefineOff + ApplicationXip3pakDefineCs], ApplicationXip3pakDefineOff)
    return lzdec.ApplicationLzdecDoDecompress(ApplicationXip3pakDefineBlk, ApplicationXip3pakDefineP, ApplicationXip3pakDefineCs, max(ApplicationXip3pakDefineUs, ApplicationXip3pakDefineCs) + 4096)
def ApplicationXip3pakDoVerify(ApplicationXip3pakDefinePakPath, ApplicationXip3pakDefineContents=None, ApplicationXip3pakDefineExtra=None, ApplicationXip3pakDefineDrop=()):
    ApplicationXip3pakDefinePak = Pak(ApplicationXip3pakDefinePakPath)
    ApplicationXip3pakDefineRepl = {}
    for ApplicationXip3pakDefineK, ApplicationXip3pakDefineV in (ApplicationXip3pakDefineContents or {}).items():
        ApplicationXip3pakDefineRepl[ApplicationXip3pakDefinePak.ApplicationXip3pakDefineEntries.index(ApplicationXip3pakDefinePak.ApplicationXip3pakDoFind(ApplicationXip3pakDefineK))] = ApplicationXip3pakDefineV
    ApplicationXip3pakDefineBlob = ApplicationXip3pakDefinePak.ApplicationXip3pakDoBuild(ApplicationXip3pakDefineContents, ApplicationXip3pakDefineExtra=ApplicationXip3pakDefineExtra, ApplicationXip3pakDefineDrop=ApplicationXip3pakDefineDrop)
    ApplicationXip3pakDefineRecs = xip3dir.ApplicationXip3dirDoWalk(ApplicationXip3pakDefineBlob, ApplicationXip3pakDefinePak.ApplicationXip3pakDefineTab)
    ApplicationXip3pakDefineOk = ApplicationXip3pakDefineBad = 0
    ApplicationXip3pakDefineWant = len(ApplicationXip3pakDefinePak.ApplicationXip3pakDefineEntries) - len(list(ApplicationXip3pakDefineDrop)) + len(list(ApplicationXip3pakDefineExtra or []))
    if len(ApplicationXip3pakDefineRecs) != ApplicationXip3pakDefineWant:
        print('entry count %d != expected %d' % (len(ApplicationXip3pakDefineRecs), ApplicationXip3pakDefineWant), file=sys.stderr)
        return 1
    ApplicationXip3pakDefineKept = [ApplicationXip3pakDefineE for ApplicationXip3pakDefineE in ApplicationXip3pakDefinePak.ApplicationXip3pakDefineEntries if ApplicationXip3pakDefineE.ApplicationXip3pakDefineName not in set((ApplicationXip3pakDoNameBytes(ApplicationXip3pakDefineD) for ApplicationXip3pakDefineD in ApplicationXip3pakDefineDrop))]
    for ApplicationXip3pakDefineI, ((ApplicationXip3pakDefineR, ApplicationXip3pakDefineKey, ApplicationXip3pakDefineS, ApplicationXip3pakDefineRec, ApplicationXip3pakDefineName), ApplicationXip3pakDefineEnt) in enumerate(zip(ApplicationXip3pakDefineRecs, ApplicationXip3pakDefineKept)):
        ApplicationXip3pakDefineGot = ApplicationXip3pakDoExtractEntry(ApplicationXip3pakDefineBlob, ApplicationXip3pakDefineRec, ApplicationXip3pakDefinePak.ApplicationXip3pakDefineTab)
        ApplicationXip3pakDefineCrc = struct.unpack_from('<I', ApplicationXip3pakDefineRec, 144)[0]
        ApplicationXip3pakDefineGood = ApplicationXip3pakDefineName == ApplicationXip3pakDefineEnt.ApplicationXip3pakDefineName and ApplicationXip3pakDefineCrc == zlib.crc32(ApplicationXip3pakDefineGot) & 4294967295
        if ApplicationXip3pakDefineI in ApplicationXip3pakDefineRepl:
            ApplicationXip3pakDefineGood = ApplicationXip3pakDefineGood and ApplicationXip3pakDefineGot == ApplicationXip3pakDefineRepl[ApplicationXip3pakDefineI]
        if ApplicationXip3pakDefineGood:
            ApplicationXip3pakDefineOk += 1
        else:
            ApplicationXip3pakDefineBad += 1
            print('  FAIL %-50s name_ok=%s crc_ok=%s' % (bytes(ApplicationXip3pakDefineName).decode('latin1')[:50], ApplicationXip3pakDefineName == ApplicationXip3pakDefineEnt.ApplicationXip3pakDefineName, ApplicationXip3pakDefineCrc == zlib.crc32(ApplicationXip3pakDefineGot) & 4294967295))
    print('%s: %d ok, %d failed (%d bytes)' % (ApplicationXip3pakDefinePakPath, ApplicationXip3pakDefineOk, ApplicationXip3pakDefineBad, len(ApplicationXip3pakDefineBlob)))
    return 1 if ApplicationXip3pakDefineBad else 0
def ApplicationXip3pakDoRebuildTest(ApplicationXip3pakDefinePaths):
    ApplicationXip3pakDefineBad = 0
    for ApplicationXip3pakDefineP in ApplicationXip3pakDefinePaths:
        ApplicationXip3pakDefinePak = Pak(ApplicationXip3pakDefineP)
        ApplicationXip3pakDefineAgain = ApplicationXip3pakDefinePak.ApplicationXip3pakDoBuild()
        ApplicationXip3pakDefineSame = ApplicationXip3pakDefineAgain == ApplicationXip3pakDefinePak.ApplicationXip3pakDefineData
        ApplicationXip3pakDefineBad += not ApplicationXip3pakDefineSame
        print('%-4s %-56s %8d -> %8d' % ('same' if ApplicationXip3pakDefineSame else 'DIFF', ApplicationXip3pakDefineP, len(ApplicationXip3pakDefinePak.ApplicationXip3pakDefineData), len(ApplicationXip3pakDefineAgain)))
        if not ApplicationXip3pakDefineSame:
            for ApplicationXip3pakDefineI in range(min(len(ApplicationXip3pakDefineAgain), len(ApplicationXip3pakDefinePak.ApplicationXip3pakDefineData))):
                if ApplicationXip3pakDefineAgain[ApplicationXip3pakDefineI] != ApplicationXip3pakDefinePak.ApplicationXip3pakDefineData[ApplicationXip3pakDefineI]:
                    print('      first difference at %#x: %02x != %02x' % (ApplicationXip3pakDefineI, ApplicationXip3pakDefineAgain[ApplicationXip3pakDefineI], ApplicationXip3pakDefinePak.ApplicationXip3pakDefineData[ApplicationXip3pakDefineI]))
                    break
    return ApplicationXip3pakDefineBad
def ApplicationXip3pakDoMain():
    if len(sys.argv) < 3:
        print(__doc__)
        return 1
    ApplicationXip3pakDefineCmd = sys.argv[1]
    if ApplicationXip3pakDefineCmd == 'list':
        ApplicationXip3pakDefinePak = Pak(sys.argv[2])
        for ApplicationXip3pakDefineI, ApplicationXip3pakDefineE in enumerate(ApplicationXip3pakDefinePak.ApplicationXip3pakDefineEntries):
            print('%3d %8d/%-8d crc=%08x %s' % (ApplicationXip3pakDefineI, ApplicationXip3pakDefineE.ApplicationXip3pakDefineCs, ApplicationXip3pakDefineE.ApplicationXip3pakDefineUs, ApplicationXip3pakDefineE.ApplicationXip3pakDefineCrc, ApplicationXip3pakDefineE.ApplicationXip3pakDefineName.decode('latin1')))
        return 0
    if ApplicationXip3pakDefineCmd == 'test':
        return 1 if ApplicationXip3pakDoRebuildTest(sys.argv[2:]) else 0
    if ApplicationXip3pakDefineCmd == 'verify':
        ApplicationXip3pakDefineContents = {}
        for ApplicationXip3pakDefineSpec in sys.argv[3:]:
            ApplicationXip3pakDefineName, ApplicationXip3pakDefine_, ApplicationXip3pakDefinePath = ApplicationXip3pakDefineSpec.partition('=')
            ApplicationXip3pakDefineContents[ApplicationXip3pakDefineName] = open(ApplicationXip3pakDefinePath, 'rb').read()
        return ApplicationXip3pakDoVerify(sys.argv[2], ApplicationXip3pakDefineContents)
    if ApplicationXip3pakDefineCmd == 'add':
        ApplicationXip3pakDefineTmpl, ApplicationXip3pakDefineOut = (sys.argv[2], sys.argv[3])
        ApplicationXip3pakDefinePak = Pak(ApplicationXip3pakDefineTmpl)
        ApplicationXip3pakDefineExtra = []
        for ApplicationXip3pakDefineSpec in sys.argv[4:]:
            ApplicationXip3pakDefineName, ApplicationXip3pakDefine_, ApplicationXip3pakDefinePath = ApplicationXip3pakDefineSpec.partition('=')
            if not ApplicationXip3pakDefinePath:
                print('bad entry %r, want NAME=FILE' % ApplicationXip3pakDefineSpec, file=sys.stderr)
                return 2
            ApplicationXip3pakDefineExtra.append((ApplicationXip3pakDefineName, open(ApplicationXip3pakDefinePath, 'rb').read()))
        ApplicationXip3pakDefineBlob = ApplicationXip3pakDefinePak.ApplicationXip3pakDoBuild(ApplicationXip3pakDefineExtra=ApplicationXip3pakDefineExtra)
        open(ApplicationXip3pakDefineOut, 'wb').write(ApplicationXip3pakDefineBlob)
        print('%s: %d -> %d entries, %d bytes' % (ApplicationXip3pakDefineOut, len(ApplicationXip3pakDefinePak.ApplicationXip3pakDefineEntries), len(ApplicationXip3pakDefinePak.ApplicationXip3pakDefineEntries) + len(ApplicationXip3pakDefineExtra), len(ApplicationXip3pakDefineBlob)))
        return 0
    if ApplicationXip3pakDefineCmd == 'remove':
        ApplicationXip3pakDefineTmpl, ApplicationXip3pakDefineOut = (sys.argv[2], sys.argv[3])
        ApplicationXip3pakDefinePak = Pak(ApplicationXip3pakDefineTmpl)
        ApplicationXip3pakDefineBlob = ApplicationXip3pakDefinePak.ApplicationXip3pakDoBuild(ApplicationXip3pakDefineDrop=sys.argv[4:])
        open(ApplicationXip3pakDefineOut, 'wb').write(ApplicationXip3pakDefineBlob)
        print('%s: %d -> %d entries, %d bytes' % (ApplicationXip3pakDefineOut, len(ApplicationXip3pakDefinePak.ApplicationXip3pakDefineEntries), len(ApplicationXip3pakDefinePak.ApplicationXip3pakDefineEntries) - len(sys.argv[4:]), len(ApplicationXip3pakDefineBlob)))
        return 0
    if ApplicationXip3pakDefineCmd == 'build':
        ApplicationXip3pakDefineTmpl, ApplicationXip3pakDefineOut = (sys.argv[2], sys.argv[3])
        ApplicationXip3pakDefinePak = Pak(ApplicationXip3pakDefineTmpl)
        ApplicationXip3pakDefineContents = {}
        for ApplicationXip3pakDefineSpec in sys.argv[4:]:
            ApplicationXip3pakDefineName, ApplicationXip3pakDefine_, ApplicationXip3pakDefinePath = ApplicationXip3pakDefineSpec.partition('=')
            if not ApplicationXip3pakDefinePath:
                print('bad replacement %r, want NAME=FILE' % ApplicationXip3pakDefineSpec, file=sys.stderr)
                return 2
            ApplicationXip3pakDefineContents[ApplicationXip3pakDefineName] = open(ApplicationXip3pakDefinePath, 'rb').read()
        ApplicationXip3pakDefineBlob = ApplicationXip3pakDefinePak.ApplicationXip3pakDoBuild(ApplicationXip3pakDefineContents)
        open(ApplicationXip3pakDefineOut, 'wb').write(ApplicationXip3pakDefineBlob)
        print('%s: %d entries, %d replaced, %d bytes' % (ApplicationXip3pakDefineOut, len(ApplicationXip3pakDefinePak.ApplicationXip3pakDefineEntries), len(ApplicationXip3pakDefineContents), len(ApplicationXip3pakDefineBlob)))
        return 0
    print('unknown command %r' % ApplicationXip3pakDefineCmd, file=sys.stderr)
    return 2
if __name__ == '__main__':
    sys.exit(ApplicationXip3pakDoMain())
