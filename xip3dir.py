import struct
import xip3tables
ApplicationXip3dirDefineREC = 156
ApplicationXip3dirDefineNAMEOFF = 16
ApplicationXip3dirDefineNAMELEN = 128
ApplicationXip3dirDefineHEAD = 24
ApplicationXip3dirDefineTAIL = 24
def ApplicationXip3dirDoLoadTable(ApplicationXip3dirDefineExe=None):
    if ApplicationXip3dirDefineExe:
        ApplicationXip3dirDefineD = open(ApplicationXip3dirDefineExe, 'rb').read()
        return ApplicationXip3dirDefineD[6114328 - 4194304:6114328 - 4194304 + 256]
    return xip3tables.ApplicationXip3tablesDefineDIRTABLE
def ApplicationXip3dirDoPadPos(ApplicationXip3dirDefineBuf):
    return ApplicationXip3dirDefineBuf[4] | ApplicationXip3dirDefineBuf[6] << 8 | ApplicationXip3dirDefineBuf[8] << 16 | ApplicationXip3dirDefineBuf[11] << 24
def ApplicationXip3dirDoPadLen(ApplicationXip3dirDefineBuf):
    return ApplicationXip3dirDefineBuf[9] | ApplicationXip3dirDefineBuf[7] << 8
def ApplicationXip3dirDoHeader(ApplicationXip3dirDefineBuf):
    import xip3hdr
    ApplicationXip3dirDefinePos = ApplicationXip3dirDoPadPos(ApplicationXip3dirDefineBuf)
    if ApplicationXip3dirDefinePos + ApplicationXip3dirDefineHEAD > len(ApplicationXip3dirDefineBuf):
        raise ValueError('header position %#x lies outside a %d byte file' % (ApplicationXip3dirDefinePos, len(ApplicationXip3dirDefineBuf)))
    ApplicationXip3dirDefineBlk = bytes(ApplicationXip3dirDefineBuf[ApplicationXip3dirDefinePos:ApplicationXip3dirDefinePos + ApplicationXip3dirDefineHEAD])
    return (ApplicationXip3dirDefinePos, xip3hdr.ApplicationXip3hdrDoFields(xip3hdr.ApplicationXip3hdrDoDecode(ApplicationXip3dirDefineBlk)))
def ApplicationXip3dirDoDecodeRecord(ApplicationXip3dirDefineBuf, ApplicationXip3dirDefineR, ApplicationXip3dirDefineKey, ApplicationXip3dirDefineS, ApplicationXip3dirDefineTab):
    ApplicationXip3dirDefineRec = bytearray(ApplicationXip3dirDefineBuf[ApplicationXip3dirDefineR:ApplicationXip3dirDefineR + ApplicationXip3dirDefineREC])
    for ApplicationXip3dirDefineK in range(ApplicationXip3dirDefineREC // 4):
        ApplicationXip3dirDefineO = 4 * ApplicationXip3dirDefineK
        ApplicationXip3dirDefineRec[ApplicationXip3dirDefineO] ^= ApplicationXip3dirDefineKey ^ ApplicationXip3dirDefineTab[ApplicationXip3dirDefineS + ApplicationXip3dirDefineR + ApplicationXip3dirDefineO & 255]
    return ApplicationXip3dirDefineRec
def ApplicationXip3dirDoKeyOf(ApplicationXip3dirDefineBuf, ApplicationXip3dirDefineR, ApplicationXip3dirDefineS, ApplicationXip3dirDefineTab):
    return ApplicationXip3dirDefineBuf[ApplicationXip3dirDefineR + 152] ^ ApplicationXip3dirDefineR + ApplicationXip3dirDefineREC & 255 ^ ApplicationXip3dirDefineTab[ApplicationXip3dirDefineS + ApplicationXip3dirDefineR + 152 & 255]
def ApplicationXip3dirDoNameOf(ApplicationXip3dirDefineRec):
    return bytes(ApplicationXip3dirDefineRec[ApplicationXip3dirDefineNAMEOFF:ApplicationXip3dirDefineNAMEOFF + ApplicationXip3dirDefineNAMELEN]).split(b'\x00')[0]
def ApplicationXip3dirDoRecord(ApplicationXip3dirDefineBuf, ApplicationXip3dirDefineR, ApplicationXip3dirDefineS, ApplicationXip3dirDefineTab):
    ApplicationXip3dirDefineKey = ApplicationXip3dirDoKeyOf(ApplicationXip3dirDefineBuf, ApplicationXip3dirDefineR, ApplicationXip3dirDefineS, ApplicationXip3dirDefineTab)
    ApplicationXip3dirDefineRec = ApplicationXip3dirDoDecodeRecord(ApplicationXip3dirDefineBuf, ApplicationXip3dirDefineR, ApplicationXip3dirDefineKey, ApplicationXip3dirDefineS, ApplicationXip3dirDefineTab)
    return (ApplicationXip3dirDefineKey, ApplicationXip3dirDefineRec)
def ApplicationXip3dirDoWalk(ApplicationXip3dirDefineBuf, ApplicationXip3dirDefineTab=None, ApplicationXip3dirDefineStart=None):
    ApplicationXip3dirDefineTab = ApplicationXip3dirDoLoadTable() if ApplicationXip3dirDefineTab is None else ApplicationXip3dirDefineTab
    ApplicationXip3dirDefinePad, ApplicationXip3dirDefineHead = ApplicationXip3dirDoHeader(ApplicationXip3dirDefineBuf)
    ApplicationXip3dirDefineCount = ApplicationXip3dirDefineHead['count']
    ApplicationXip3dirDefinePadLen = ApplicationXip3dirDoPadLen(ApplicationXip3dirDefineBuf) or ApplicationXip3dirDefineTAIL
    ApplicationXip3dirDefineR = ApplicationXip3dirDefineHead['dir_start'] if ApplicationXip3dirDefineStart is None else ApplicationXip3dirDefineStart
    ApplicationXip3dirDefineGot = []
    for ApplicationXip3dirDefineI in range(ApplicationXip3dirDefineCount):
        if ApplicationXip3dirDefineR + ApplicationXip3dirDefineREC > len(ApplicationXip3dirDefineBuf):
            break
        ApplicationXip3dirDefineS = ApplicationXip3dirDefineCount - ApplicationXip3dirDefineI - ApplicationXip3dirDefineR & 255
        ApplicationXip3dirDefineKey, ApplicationXip3dirDefineRec = ApplicationXip3dirDoRecord(ApplicationXip3dirDefineBuf, ApplicationXip3dirDefineR, ApplicationXip3dirDefineS, ApplicationXip3dirDefineTab)
        ApplicationXip3dirDefineGot.append((ApplicationXip3dirDefineR, ApplicationXip3dirDefineKey, ApplicationXip3dirDefineS, ApplicationXip3dirDefineRec, ApplicationXip3dirDoNameOf(ApplicationXip3dirDefineRec)))
        ApplicationXip3dirDefineR += ApplicationXip3dirDefineREC + struct.unpack_from('<I', ApplicationXip3dirDefineRec, 0)[0]
        if ApplicationXip3dirDefinePad and ApplicationXip3dirDefineR == ApplicationXip3dirDefinePad:
            ApplicationXip3dirDefineR += ApplicationXip3dirDefinePadLen
    ApplicationXip3dirDoWalk.tail = len(ApplicationXip3dirDefineBuf) - ApplicationXip3dirDefineR
    return ApplicationXip3dirDefineGot
ApplicationXip3dirDoWalk.tail = 0
def ApplicationXip3dirDoRecords(ApplicationXip3dirDefinePath, ApplicationXip3dirDefineExe=None):
    return ApplicationXip3dirDoWalk(open(ApplicationXip3dirDefinePath, 'rb').read(), ApplicationXip3dirDoLoadTable(ApplicationXip3dirDefineExe))
if __name__ == '__main__':
    import sys
    for ApplicationXip3dirDefinePath in sys.argv[1:]:
        ApplicationXip3dirDefineRecs = ApplicationXip3dirDoRecords(ApplicationXip3dirDefinePath)
        ApplicationXip3dirDefinePad, ApplicationXip3dirDefineHead = ApplicationXip3dirDoHeader(open(ApplicationXip3dirDefinePath, 'rb').read())
        print('== %s  %d entries (header says %d)  pad %#x  tail %d' % (ApplicationXip3dirDefinePath, len(ApplicationXip3dirDefineRecs), ApplicationXip3dirDefineHead['count'], ApplicationXip3dirDefinePad, ApplicationXip3dirDoWalk.tail))
        for ApplicationXip3dirDefineR, ApplicationXip3dirDefineKey, ApplicationXip3dirDefineSv, ApplicationXip3dirDefineRec, ApplicationXip3dirDefineName in ApplicationXip3dirDefineRecs:
            print('   %#08x key=%02x s=%02x size=%d/%d @%#x  %s' % (ApplicationXip3dirDefineR, ApplicationXip3dirDefineKey, ApplicationXip3dirDefineSv, struct.unpack_from('<I', ApplicationXip3dirDefineRec, 0)[0], struct.unpack_from('<I', ApplicationXip3dirDefineRec, 4)[0], struct.unpack_from('<I', ApplicationXip3dirDefineRec, 152)[0], ApplicationXip3dirDefineName.decode('latin-1')))
