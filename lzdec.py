ApplicationLzdecDefineMAXDIST = 65536
class DecodeError(Exception):
    pass
class EndOfStream(Exception):
    pass
def ApplicationLzdecDoDecompress(ApplicationLzdecDefineSrc, ApplicationLzdecDefineStart=0, ApplicationLzdecDefineEnd=None, ApplicationLzdecDefineCap=1 << 24, ApplicationLzdecDefineSeed=b'', ApplicationLzdecDefineTrace=None):
    ApplicationLzdecDefineP = ApplicationLzdecDefineStart
    ApplicationLzdecDefineStop = len(ApplicationLzdecDefineSrc) if ApplicationLzdecDefineEnd is None else ApplicationLzdecDefineEnd
    ApplicationLzdecDefineOut = bytearray(ApplicationLzdecDefineSeed)
    ApplicationLzdecDefineSeedlen = len(ApplicationLzdecDefineOut)
    def ApplicationLzdecDefineMark():
        if ApplicationLzdecDefineTrace is not None:
            ApplicationLzdecDefineTrace.append((len(ApplicationLzdecDefineOut) - ApplicationLzdecDefineSeedlen, ApplicationLzdecDefineP - ApplicationLzdecDefineStart))
    def ApplicationLzdecDefineRd():
        nonlocal ApplicationLzdecDefineP
        if ApplicationLzdecDefineP >= ApplicationLzdecDefineStop:
            raise DecodeError('input exhausted')
        ApplicationLzdecDefineB = ApplicationLzdecDefineSrc[ApplicationLzdecDefineP]
        ApplicationLzdecDefineP += 1
        return ApplicationLzdecDefineB
    def ApplicationLzdecDefinePut(ApplicationLzdecDefineN):
        nonlocal ApplicationLzdecDefineP
        if ApplicationLzdecDefineN < 0 or ApplicationLzdecDefineP + ApplicationLzdecDefineN > ApplicationLzdecDefineStop:
            raise DecodeError('literal run past block end')
        ApplicationLzdecDefineOut.extend(ApplicationLzdecDefineSrc[ApplicationLzdecDefineP:ApplicationLzdecDefineP + ApplicationLzdecDefineN])
        ApplicationLzdecDefineP += ApplicationLzdecDefineN
        ApplicationLzdecDefineMark()
    def ApplicationLzdecDefineCopy(ApplicationLzdecDefineD, ApplicationLzdecDefineN):
        if ApplicationLzdecDefineD <= 0 or ApplicationLzdecDefineN < 0:
            raise DecodeError('bad match')
        if ApplicationLzdecDefineD > len(ApplicationLzdecDefineOut):
            raise DecodeError('distance %d > %d bytes of output' % (ApplicationLzdecDefineD, len(ApplicationLzdecDefineOut)))
        for ApplicationLzdecDefine_ in range(ApplicationLzdecDefineN):
            ApplicationLzdecDefineOut.append(ApplicationLzdecDefineOut[-ApplicationLzdecDefineD])
        ApplicationLzdecDefineMark()
    def ApplicationLzdecDefineExtended(ApplicationLzdecDefineBias):
        ApplicationLzdecDefineN = 0
        while True:
            ApplicationLzdecDefineB = ApplicationLzdecDefineRd()
            if ApplicationLzdecDefineB:
                return ApplicationLzdecDefineN + ApplicationLzdecDefineB + ApplicationLzdecDefineBias
            ApplicationLzdecDefineN += 255
    def ApplicationLzdecDefineU16():
        nonlocal ApplicationLzdecDefineP
        if ApplicationLzdecDefineP + 1 >= ApplicationLzdecDefineStop:
            raise DecodeError('truncated distance field')
        ApplicationLzdecDefineW = ApplicationLzdecDefineSrc[ApplicationLzdecDefineP] | ApplicationLzdecDefineSrc[ApplicationLzdecDefineP + 1] << 8
        ApplicationLzdecDefineP += 2
        return ApplicationLzdecDefineW
    def ApplicationLzdecDefineMatch(ApplicationLzdecDefineT):
        if ApplicationLzdecDefineT >= 64:
            ApplicationLzdecDefineB = ApplicationLzdecDefineRd()
            ApplicationLzdecDefineCopy((ApplicationLzdecDefineT >> 2 & 7) + (ApplicationLzdecDefineB << 3) + 1, (ApplicationLzdecDefineT >> 5) + 1)
            return ApplicationLzdecDefineT & 3
        if ApplicationLzdecDefineT >= 32:
            ApplicationLzdecDefineN = ApplicationLzdecDefineT & 31
            if ApplicationLzdecDefineN == 0:
                ApplicationLzdecDefineN = ApplicationLzdecDefineExtended(31)
            ApplicationLzdecDefineW = ApplicationLzdecDefineU16()
            ApplicationLzdecDefineCopy((ApplicationLzdecDefineW >> 2) + 1, ApplicationLzdecDefineN + 2)
            return ApplicationLzdecDefineW & 3
        if ApplicationLzdecDefineT >= 16:
            ApplicationLzdecDefineN = ApplicationLzdecDefineT & 7
            if ApplicationLzdecDefineN == 0:
                ApplicationLzdecDefineN = ApplicationLzdecDefineExtended(7)
            ApplicationLzdecDefineW = ApplicationLzdecDefineU16()
            ApplicationLzdecDefineD = ((ApplicationLzdecDefineT & 8) << 11) + (ApplicationLzdecDefineW >> 2) + 16384
            if ApplicationLzdecDefineW >> 2 == 0 and (not ApplicationLzdecDefineT & 8):
                raise EndOfStream()
            ApplicationLzdecDefineCopy(ApplicationLzdecDefineD, ApplicationLzdecDefineN + 2)
            return ApplicationLzdecDefineW & 3
        ApplicationLzdecDefineCopy((ApplicationLzdecDefineT >> 2) + (ApplicationLzdecDefineRd() << 2) + 2049, 3)
        return ApplicationLzdecDefineT & 3
    try:
        ApplicationLzdecDefineFirst = ApplicationLzdecDefineSrc[ApplicationLzdecDefineP] if ApplicationLzdecDefineP < ApplicationLzdecDefineStop else 0
        if ApplicationLzdecDefineFirst > 17:
            ApplicationLzdecDefineP += 1
            ApplicationLzdecDefinePut(ApplicationLzdecDefineFirst - 17)
            ApplicationLzdecDefineT = ApplicationLzdecDefineRd()
            while True:
                ApplicationLzdecDefineLit = ApplicationLzdecDefineMatch(ApplicationLzdecDefineT)
                if not ApplicationLzdecDefineLit:
                    break
                ApplicationLzdecDefinePut(ApplicationLzdecDefineLit)
                ApplicationLzdecDefineMark()
                ApplicationLzdecDefineT = ApplicationLzdecDefineRd()
        while True:
            ApplicationLzdecDefineMark()
            if len(ApplicationLzdecDefineOut) > ApplicationLzdecDefineCap:
                raise DecodeError('output cap exceeded')
            ApplicationLzdecDefineT = ApplicationLzdecDefineRd()
            if ApplicationLzdecDefineT >= 16:
                ApplicationLzdecDefineLit = ApplicationLzdecDefineMatch(ApplicationLzdecDefineT)
                while ApplicationLzdecDefineLit:
                    ApplicationLzdecDefinePut(ApplicationLzdecDefineLit)
                    ApplicationLzdecDefineLit = ApplicationLzdecDefineMatch(ApplicationLzdecDefineRd())
                continue
            ApplicationLzdecDefinePut(ApplicationLzdecDefineExtended(15) + 3 if ApplicationLzdecDefineT == 0 else ApplicationLzdecDefineT + 3)
            ApplicationLzdecDefineT = ApplicationLzdecDefineRd()
            if ApplicationLzdecDefineT >= 16:
                ApplicationLzdecDefineLit = ApplicationLzdecDefineMatch(ApplicationLzdecDefineT)
                while ApplicationLzdecDefineLit:
                    ApplicationLzdecDefinePut(ApplicationLzdecDefineLit)
                    ApplicationLzdecDefineLit = ApplicationLzdecDefineMatch(ApplicationLzdecDefineRd())
                continue
            ApplicationLzdecDefineCopy(2049 + (ApplicationLzdecDefineT >> 2) + (ApplicationLzdecDefineRd() << 2), 3)
            ApplicationLzdecDefineLit = ApplicationLzdecDefineT & 3
            while ApplicationLzdecDefineLit:
                ApplicationLzdecDefinePut(ApplicationLzdecDefineLit)
                ApplicationLzdecDefineLit = ApplicationLzdecDefineMatch(ApplicationLzdecDefineRd())
    except EndOfStream:
        pass
    except DecodeError as ApplicationLzdecDefineEx:
        ApplicationLzdecDefineEx.partial = bytes(ApplicationLzdecDefineOut[ApplicationLzdecDefineSeedlen:])
        raise
    if ApplicationLzdecDefineP != ApplicationLzdecDefineStop:
        raise DecodeError('stream ended at %#x, block end is %#x' % (ApplicationLzdecDefineP, ApplicationLzdecDefineStop))
    return bytes(ApplicationLzdecDefineOut[ApplicationLzdecDefineSeedlen:])
