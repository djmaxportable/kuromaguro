import math
import struct
import xip3head
import xip3tables
ApplicationXip3hdrDefineHDR = 24
ApplicationXip3hdrDefineDEC = 12
ApplicationXip3hdrDefineVER = b'\x03\x11'
ApplicationXip3hdrDefineFLAGS = b'\x00\x00\x01'
ApplicationXip3hdrDefineTAIL = 21
ApplicationXip3hdrDefineCHAINXOR = 2560137368
ApplicationXip3hdrDefineU16 = struct.Struct('<H')
ApplicationXip3hdrDefineU32 = struct.Struct('<I')
ApplicationXip3hdrDefineU64 = struct.Struct('<Q')
def ApplicationXip3hdrDoCheckByte(ApplicationXip3hdrDefineDec):
    ApplicationXip3hdrDefineB = (ApplicationXip3hdrDefineDec[0] << 10 & 255) * (ApplicationXip3hdrDefineDec[1] << 1 & 255) & 255
    ApplicationXip3hdrDefineCond = 0 if ApplicationXip3hdrDefineB == 0 and ApplicationXip3hdrDefineDec[10] == 0 else 1
    ApplicationXip3hdrDefineV = (ApplicationXip3hdrDefineCond ^ ApplicationXip3hdrDefineDec[6]) * ApplicationXip3hdrDefineDec[2] & 255
    return ~ApplicationXip3hdrDefineV & 255
def ApplicationXip3hdrDoIsPrime(ApplicationXip3hdrDefineN):
    if ApplicationXip3hdrDefineN < 2:
        return False
    for ApplicationXip3hdrDefineP in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if ApplicationXip3hdrDefineN % ApplicationXip3hdrDefineP == 0:
            return ApplicationXip3hdrDefineN == ApplicationXip3hdrDefineP
    ApplicationXip3hdrDefineD, ApplicationXip3hdrDefineS = (ApplicationXip3hdrDefineN - 1, 0)
    while ApplicationXip3hdrDefineD % 2 == 0:
        ApplicationXip3hdrDefineD //= 2
        ApplicationXip3hdrDefineS += 1
    for ApplicationXip3hdrDefineA in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        ApplicationXip3hdrDefineX = pow(ApplicationXip3hdrDefineA, ApplicationXip3hdrDefineD, ApplicationXip3hdrDefineN)
        if ApplicationXip3hdrDefineX in (1, ApplicationXip3hdrDefineN - 1):
            continue
        for ApplicationXip3hdrDefine_ in range(ApplicationXip3hdrDefineS - 1):
            ApplicationXip3hdrDefineX = ApplicationXip3hdrDefineX * ApplicationXip3hdrDefineX % ApplicationXip3hdrDefineN
            if ApplicationXip3hdrDefineX == ApplicationXip3hdrDefineN - 1:
                break
        else:
            return False
    return True
def ApplicationXip3hdrDoFactor(ApplicationXip3hdrDefineN, ApplicationXip3hdrDefineSeed=0):
    if ApplicationXip3hdrDefineN == 1:
        return []
    if ApplicationXip3hdrDoIsPrime(ApplicationXip3hdrDefineN):
        return [ApplicationXip3hdrDefineN]
    ApplicationXip3hdrDefineC = 1
    while True:
        ApplicationXip3hdrDefineC += 1
        ApplicationXip3hdrDefineX = ApplicationXip3hdrDefineY = 2 + ApplicationXip3hdrDefineSeed
        ApplicationXip3hdrDefineD = 1
        while ApplicationXip3hdrDefineD == 1:
            ApplicationXip3hdrDefineX = (ApplicationXip3hdrDefineX * ApplicationXip3hdrDefineX + ApplicationXip3hdrDefineC) % ApplicationXip3hdrDefineN
            ApplicationXip3hdrDefineY = (ApplicationXip3hdrDefineY * ApplicationXip3hdrDefineY + ApplicationXip3hdrDefineC) % ApplicationXip3hdrDefineN
            ApplicationXip3hdrDefineY = (ApplicationXip3hdrDefineY * ApplicationXip3hdrDefineY + ApplicationXip3hdrDefineC) % ApplicationXip3hdrDefineN
            ApplicationXip3hdrDefineD = math.gcd(abs(ApplicationXip3hdrDefineX - ApplicationXip3hdrDefineY), ApplicationXip3hdrDefineN)
        if ApplicationXip3hdrDefineD != ApplicationXip3hdrDefineN:
            return ApplicationXip3hdrDoFactor(ApplicationXip3hdrDefineD, ApplicationXip3hdrDefineSeed + 1) + ApplicationXip3hdrDoFactor(ApplicationXip3hdrDefineN // ApplicationXip3hdrDefineD, ApplicationXip3hdrDefineSeed + 1)
ApplicationXip3hdrDefineInv = {}
def ApplicationXip3hdrDoInverseExp(ApplicationXip3hdrDefineIdx):
    if ApplicationXip3hdrDefineIdx not in ApplicationXip3hdrDefineInv:
        ApplicationXip3hdrDefineE, ApplicationXip3hdrDefineM = xip3tables.ApplicationXip3tablesDoHeadConst(ApplicationXip3hdrDefineIdx)
        ApplicationXip3hdrDefinePhi = 1
        for ApplicationXip3hdrDefineP in ApplicationXip3hdrDoFactor(ApplicationXip3hdrDefineM):
            ApplicationXip3hdrDefinePhi *= ApplicationXip3hdrDefineP - 1
        ApplicationXip3hdrDefineD = pow(ApplicationXip3hdrDefineE, -1, ApplicationXip3hdrDefinePhi)
        assert math.gcd(ApplicationXip3hdrDefineE, ApplicationXip3hdrDefinePhi) == 1
        ApplicationXip3hdrDefineInv[ApplicationXip3hdrDefineIdx] = (ApplicationXip3hdrDefineD, ApplicationXip3hdrDefineE, ApplicationXip3hdrDefineM)
    return ApplicationXip3hdrDefineInv[ApplicationXip3hdrDefineIdx]
def ApplicationXip3hdrDoPreimage(ApplicationXip3hdrDefineTarget, ApplicationXip3hdrDefineIdx, ApplicationXip3hdrDefineLimit=1 << 26):
    ApplicationXip3hdrDefineD, ApplicationXip3hdrDefineE, ApplicationXip3hdrDefineM = ApplicationXip3hdrDoInverseExp(ApplicationXip3hdrDefineIdx)
    ApplicationXip3hdrDefineT = int.from_bytes(ApplicationXip3hdrDefineTarget, 'little')
    ApplicationXip3hdrDefineK = 0
    while ApplicationXip3hdrDefineK < ApplicationXip3hdrDefineLimit:
        ApplicationXip3hdrDefineX = ApplicationXip3hdrDefineT + (ApplicationXip3hdrDefineK << 32)
        if ApplicationXip3hdrDefineX >= ApplicationXip3hdrDefineM:
            raise ValueError('no preimage for %r at idx %d' % (ApplicationXip3hdrDefineTarget, ApplicationXip3hdrDefineIdx))
        if ApplicationXip3hdrDefineX and math.gcd(ApplicationXip3hdrDefineX, ApplicationXip3hdrDefineM) == 1:
            ApplicationXip3hdrDefineV = pow(ApplicationXip3hdrDefineX, ApplicationXip3hdrDefineD, ApplicationXip3hdrDefineM)
            if pow(ApplicationXip3hdrDefineV, ApplicationXip3hdrDefineE, ApplicationXip3hdrDefineM) == ApplicationXip3hdrDefineX:
                return ApplicationXip3hdrDefineV.to_bytes(8, 'little')
        ApplicationXip3hdrDefineK += 1
    raise ValueError('preimage search exhausted')
def ApplicationXip3hdrDoDecode(ApplicationXip3hdrDefineBlob):
    ApplicationXip3hdrDefineH = bytearray(ApplicationXip3hdrDefineBlob[:ApplicationXip3hdrDefineHDR])
    xip3head.ApplicationXip3headDoHeadXor(ApplicationXip3hdrDefineH, ApplicationXip3hdrDefineHDR)
    ApplicationXip3hdrDefineDec = xip3head.ApplicationXip3headDoXform(bytes(ApplicationXip3hdrDefineH), ApplicationXip3hdrDefineDEC, ApplicationXip3hdrDefineDEC)
    if ApplicationXip3hdrDefineDec[11] != ApplicationXip3hdrDoCheckByte(ApplicationXip3hdrDefineDec):
        raise ValueError('bad header check byte: %s' % ApplicationXip3hdrDefineDec.hex())
    return ApplicationXip3hdrDefineDec
def ApplicationXip3hdrDoFields(ApplicationXip3hdrDefineDec):
    return dict(version=ApplicationXip3hdrDefineDec[0:2], dir_start=ApplicationXip3hdrDefineU16.unpack_from(ApplicationXip3hdrDefineDec, 2)[0], count=ApplicationXip3hdrDefineU16.unpack_from(ApplicationXip3hdrDefineDec, 6)[0], flags=ApplicationXip3hdrDefineDec[8:11], check=ApplicationXip3hdrDefineDec[11])
def ApplicationXip3hdrDoEncode(ApplicationXip3hdrDefineCount, ApplicationXip3hdrDefineDirStart, ApplicationXip3hdrDefineVersion=ApplicationXip3hdrDefineVER, ApplicationXip3hdrDefineFlags=ApplicationXip3hdrDefineFLAGS):
    if not 0 <= ApplicationXip3hdrDefineCount <= 65535:
        raise ValueError('count %d does not fit in 16 bits' % ApplicationXip3hdrDefineCount)
    ApplicationXip3hdrDefineDec = bytearray(ApplicationXip3hdrDefineVersion + ApplicationXip3hdrDefineU16.pack(ApplicationXip3hdrDefineDirStart) + b'\x00\x00' + ApplicationXip3hdrDefineU16.pack(ApplicationXip3hdrDefineCount) + bytes(ApplicationXip3hdrDefineFlags) + b'\x00')
    ApplicationXip3hdrDefineDec[11] = ApplicationXip3hdrDoCheckByte(ApplicationXip3hdrDefineDec)
    ApplicationXip3hdrDefineRaw = b''.join((ApplicationXip3hdrDoPreimage(bytes(ApplicationXip3hdrDefineDec[4 * ApplicationXip3hdrDefineI:4 * ApplicationXip3hdrDefineI + 4]), ApplicationXip3hdrDefineDEC + ApplicationXip3hdrDefineI) for ApplicationXip3hdrDefineI in range(3)))
    ApplicationXip3hdrDefineOut = bytearray(ApplicationXip3hdrDefineRaw)
    ApplicationXip3hdrDefineKey = ApplicationXip3hdrDefineHDR ^ ApplicationXip3hdrDefineCHAINXOR
    ApplicationXip3hdrDefineOut[0:4] = bytes((ApplicationXip3hdrDefineA ^ ApplicationXip3hdrDefineB for ApplicationXip3hdrDefineA, ApplicationXip3hdrDefineB in zip(ApplicationXip3hdrDefineRaw[0:4], ApplicationXip3hdrDefineU32.pack(ApplicationXip3hdrDefineKey))))
    ApplicationXip3hdrDefineChain = ApplicationXip3hdrDefineU32.unpack_from(ApplicationXip3hdrDefineOut, 0)[0]
    ApplicationXip3hdrDefineK = ApplicationXip3hdrDefineHDR - 7 >> 2
    ApplicationXip3hdrDefineP = 16
    for ApplicationXip3hdrDefine_ in range((ApplicationXip3hdrDefineK + 3) // 4):
        ApplicationXip3hdrDefineOut[ApplicationXip3hdrDefineP:ApplicationXip3hdrDefineP + 4] = bytes((ApplicationXip3hdrDefineA ^ ApplicationXip3hdrDefineB for ApplicationXip3hdrDefineA, ApplicationXip3hdrDefineB in zip(ApplicationXip3hdrDefineRaw[ApplicationXip3hdrDefineP:ApplicationXip3hdrDefineP + 4], ApplicationXip3hdrDefineU32.pack(ApplicationXip3hdrDefineChain))))
        ApplicationXip3hdrDefineP += 4
    return bytes(ApplicationXip3hdrDefineOut)
