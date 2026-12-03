import struct
import xip3tables
ApplicationXip3headDefineU32 = struct.Struct('<I')
ApplicationXip3headDefineU64 = struct.Struct('<Q')
def ApplicationXip3headDoHdrSizes(ApplicationXip3headDefineB):
    ApplicationXip3headDefineH1 = ApplicationXip3headDefineB[1] | ApplicationXip3headDefineB[3] << 8 | ApplicationXip3headDefineB[0] << 16 | ApplicationXip3headDefineB[5] << 24
    ApplicationXip3headDefineH2 = ApplicationXip3headDefineB[6] | ApplicationXip3headDefineB[4] << 8 | ApplicationXip3headDefineB[7] << 16 | ApplicationXip3headDefineB[2] << 24
    return (ApplicationXip3headDefineH1, ApplicationXip3headDefineH2)
def ApplicationXip3headDoHeadXor(ApplicationXip3headDefineBuf, ApplicationXip3headDefineN):
    if ApplicationXip3headDefineN < 4:
        return ApplicationXip3headDefineBuf
    ApplicationXip3headDefineKey = ApplicationXip3headDefineN ^ 2560137368
    ApplicationXip3headDefineFirst = ApplicationXip3headDefineU32.unpack_from(ApplicationXip3headDefineBuf, 0)[0]
    ApplicationXip3headDefineU32.pack_into(ApplicationXip3headDefineBuf, 0, ApplicationXip3headDefineFirst ^ ApplicationXip3headDefineKey)
    ApplicationXip3headDefineKey = ApplicationXip3headDefineFirst
    ApplicationXip3headDefineP = 16
    ApplicationXip3headDefineK = ApplicationXip3headDefineN - 7 >> 2
    for ApplicationXip3headDefine_ in range((ApplicationXip3headDefineK + 3) // 4):
        if ApplicationXip3headDefineP + 4 > ApplicationXip3headDefineN:
            break
        ApplicationXip3headDefineU32.pack_into(ApplicationXip3headDefineBuf, ApplicationXip3headDefineP, ApplicationXip3headDefineU32.unpack_from(ApplicationXip3headDefineBuf, ApplicationXip3headDefineP)[0] ^ ApplicationXip3headDefineKey)
        ApplicationXip3headDefineP += 4
    return ApplicationXip3headDefineBuf
def ApplicationXip3headDoXform(ApplicationXip3headDefineSrc, ApplicationXip3headDefineN, ApplicationXip3headDefineIdx):
    ApplicationXip3headDefineHeadT1, ApplicationXip3headDefineHeadT2 = (xip3tables.ApplicationXip3tablesDefineHEADT1, xip3tables.ApplicationXip3tablesDefineHEADT2)
    ApplicationXip3headDefineOut = bytearray(ApplicationXip3headDefineN)
    ApplicationXip3headDefineI = 0
    while ApplicationXip3headDefineI < ApplicationXip3headDefineN:
        ApplicationXip3headDefineO = 8 * (ApplicationXip3headDefineIdx & 255)
        ApplicationXip3headDefineV = ApplicationXip3headDefineU64.unpack_from(ApplicationXip3headDefineSrc, 2 * ApplicationXip3headDefineI)[0]
        ApplicationXip3headDefineR = pow(ApplicationXip3headDefineV, ApplicationXip3headDefineU64.unpack_from(ApplicationXip3headDefineHeadT1, ApplicationXip3headDefineO)[0], ApplicationXip3headDefineU64.unpack_from(ApplicationXip3headDefineHeadT2, ApplicationXip3headDefineO)[0])
        ApplicationXip3headDefineU32.pack_into(ApplicationXip3headDefineOut, ApplicationXip3headDefineI, ApplicationXip3headDefineR & 4294967295)
        ApplicationXip3headDefineIdx += 1
        ApplicationXip3headDefineI += 4
    return bytes(ApplicationXip3headDefineOut)
def ApplicationXip3headDoDecode(ApplicationXip3headDefineBlock, ApplicationXip3headDefineOff=0):
    ApplicationXip3headDefineH1, ApplicationXip3headDefineH2 = ApplicationXip3headDoHdrSizes(ApplicationXip3headDefineBlock[:8])
    ApplicationXip3headDefineBlk = bytearray(ApplicationXip3headDefineBlock)
    if ApplicationXip3headDefineH1 == 0 and ApplicationXip3headDefineH2 == 0:
        return (ApplicationXip3headDefineBlk, 8)
    ApplicationXip3headDefineHead = bytearray(ApplicationXip3headDefineBlk[8:8 + ApplicationXip3headDefineH1])
    ApplicationXip3headDoHeadXor(ApplicationXip3headDefineHead, ApplicationXip3headDefineH1)
    ApplicationXip3headDefineP = 8 + ApplicationXip3headDefineH1 - ApplicationXip3headDefineH2
    ApplicationXip3headDefineBlk[ApplicationXip3headDefineP:ApplicationXip3headDefineP + ApplicationXip3headDefineH2] = ApplicationXip3headDoXform(ApplicationXip3headDefineHead, ApplicationXip3headDefineH2, ApplicationXip3headDefineOff & 255)
    return (ApplicationXip3headDefineBlk, ApplicationXip3headDefineP)
