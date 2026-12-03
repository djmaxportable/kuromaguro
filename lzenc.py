import sys
ApplicationLzencDefineWINDOW = 49151
ApplicationLzencDefineMINMATCH = 3
ApplicationLzencDefineHASHLEN = 3
ApplicationLzencDefineMAXCHAIN = 64
ApplicationLzencDefineEOS = b'\x11\x00\x00'
def ApplicationLzencDoRun(ApplicationLzencDefineOut, ApplicationLzencDefineCount):
    if ApplicationLzencDefineCount < 4:
        raise ValueError('literal run too short: %d' % ApplicationLzencDefineCount)
    if ApplicationLzencDefineCount <= 18:
        ApplicationLzencDefineOut.append(ApplicationLzencDefineCount - 3)
    else:
        ApplicationLzencDefineK, ApplicationLzencDefineB = divmod(ApplicationLzencDefineCount - 19, 255)
        ApplicationLzencDefineOut.append(0)
        ApplicationLzencDefineOut += b'\x00' * ApplicationLzencDefineK
        ApplicationLzencDefineOut.append(ApplicationLzencDefineB + 1)
def ApplicationLzencDoMatch(ApplicationLzencDefineOut, ApplicationLzencDefineDist, ApplicationLzencDefineLength, ApplicationLzencDefineTail, ApplicationLzencDefineAllowD=True):
    if ApplicationLzencDefineLength <= 8 and ApplicationLzencDefineDist <= 2048:
        ApplicationLzencDefineOut.append(ApplicationLzencDefineLength - 1 << 5 | (ApplicationLzencDefineDist - 1 & 7) << 2 | ApplicationLzencDefineTail)
        ApplicationLzencDefineOut.append(ApplicationLzencDefineDist - 1 >> 3)
    elif ApplicationLzencDefineAllowD and ApplicationLzencDefineLength == 3 and (ApplicationLzencDefineDist <= 3072):
        ApplicationLzencDefineQ = ApplicationLzencDefineDist - 2049
        ApplicationLzencDefineOut.append((ApplicationLzencDefineQ & 3) << 2 | ApplicationLzencDefineTail)
        ApplicationLzencDefineOut.append(ApplicationLzencDefineQ >> 2)
    elif ApplicationLzencDefineLength <= 33 and ApplicationLzencDefineDist <= 16384:
        ApplicationLzencDefineOut.append(32 | ApplicationLzencDefineLength - 2)
        ApplicationLzencDefineOut += (ApplicationLzencDefineDist - 1 << 2 | ApplicationLzencDefineTail).to_bytes(2, 'little')
    elif ApplicationLzencDefineDist <= 16384:
        ApplicationLzencDefineK, ApplicationLzencDefineB = divmod(ApplicationLzencDefineLength - 34, 255)
        ApplicationLzencDefineOut.append(32)
        ApplicationLzencDefineOut += b'\x00' * ApplicationLzencDefineK
        ApplicationLzencDefineOut.append(ApplicationLzencDefineB + 1)
        ApplicationLzencDefineOut += (ApplicationLzencDefineDist - 1 << 2 | ApplicationLzencDefineTail).to_bytes(2, 'little')
    else:
        ApplicationLzencDefineHigh = 8 if ApplicationLzencDefineDist >= 32768 else 0
        ApplicationLzencDefineBase = 32768 if ApplicationLzencDefineDist >= 32768 else 16384
        if ApplicationLzencDefineLength <= 9:
            ApplicationLzencDefineOut.append(16 | ApplicationLzencDefineHigh | ApplicationLzencDefineLength - 2)
        else:
            ApplicationLzencDefineK, ApplicationLzencDefineB = divmod(ApplicationLzencDefineLength - 10, 255)
            ApplicationLzencDefineOut.append(16 | ApplicationLzencDefineHigh)
            ApplicationLzencDefineOut += b'\x00' * ApplicationLzencDefineK
            ApplicationLzencDefineOut.append(ApplicationLzencDefineB + 1)
        ApplicationLzencDefineOut += (ApplicationLzencDefineDist - ApplicationLzencDefineBase << 2 | ApplicationLzencDefineTail).to_bytes(2, 'little')
def ApplicationLzencDoBestMatch(ApplicationLzencDefineData, ApplicationLzencDefineI, ApplicationLzencDefineHead, ApplicationLzencDefinePrev, ApplicationLzencDefineLimitPos):
    ApplicationLzencDefineN = len(ApplicationLzencDefineData)
    ApplicationLzencDefineBestLen = 0
    ApplicationLzencDefineBestDist = 0
    if ApplicationLzencDefineI + ApplicationLzencDefineMINMATCH > ApplicationLzencDefineN:
        return (0, 0)
    ApplicationLzencDefineCand = ApplicationLzencDefineHead.get(ApplicationLzencDefineData[ApplicationLzencDefineI:ApplicationLzencDefineI + ApplicationLzencDefineHASHLEN], -1)
    ApplicationLzencDefineMaxl = ApplicationLzencDefineN - ApplicationLzencDefineI
    ApplicationLzencDefineChain = 0
    while ApplicationLzencDefineCand >= 0 and ApplicationLzencDefineCand >= ApplicationLzencDefineLimitPos and (ApplicationLzencDefineChain < ApplicationLzencDefineMAXCHAIN):
        if ApplicationLzencDefineBestLen < ApplicationLzencDefineMaxl and ApplicationLzencDefineData[ApplicationLzencDefineCand + ApplicationLzencDefineBestLen] == ApplicationLzencDefineData[ApplicationLzencDefineI + ApplicationLzencDefineBestLen]:
            ApplicationLzencDefineLn = 0
            ApplicationLzencDefineStep = 16
            while ApplicationLzencDefineLn + ApplicationLzencDefineStep <= ApplicationLzencDefineMaxl and ApplicationLzencDefineData[ApplicationLzencDefineCand + ApplicationLzencDefineLn:ApplicationLzencDefineCand + ApplicationLzencDefineLn + ApplicationLzencDefineStep] == ApplicationLzencDefineData[ApplicationLzencDefineI + ApplicationLzencDefineLn:ApplicationLzencDefineI + ApplicationLzencDefineLn + ApplicationLzencDefineStep]:
                ApplicationLzencDefineLn += ApplicationLzencDefineStep
                ApplicationLzencDefineStep = min(ApplicationLzencDefineStep * 2, 1024)
            while ApplicationLzencDefineLn < ApplicationLzencDefineMaxl and ApplicationLzencDefineData[ApplicationLzencDefineCand + ApplicationLzencDefineLn] == ApplicationLzencDefineData[ApplicationLzencDefineI + ApplicationLzencDefineLn]:
                ApplicationLzencDefineLn += 1
            if ApplicationLzencDefineLn > ApplicationLzencDefineBestLen:
                ApplicationLzencDefineBestLen = ApplicationLzencDefineLn
                ApplicationLzencDefineBestDist = ApplicationLzencDefineI - ApplicationLzencDefineCand
                if ApplicationLzencDefineLn >= 1024:
                    break
        ApplicationLzencDefineCand = ApplicationLzencDefinePrev[ApplicationLzencDefineCand]
        ApplicationLzencDefineChain += 1
    return (ApplicationLzencDefineBestLen, ApplicationLzencDefineBestDist)
def ApplicationLzencDoCompress(ApplicationLzencDefineData, ApplicationLzencDefinePlan=None):
    ApplicationLzencDefineData = bytes(ApplicationLzencDefineData)
    ApplicationLzencDefineN = len(ApplicationLzencDefineData)
    if ApplicationLzencDefineN == 0:
        return ApplicationLzencDefineEOS
    ApplicationLzencDefineHead = {}
    ApplicationLzencDefinePrev = [-1] * ApplicationLzencDefineN
    ApplicationLzencDefineGaps = []
    ApplicationLzencDefineMatches = []
    ApplicationLzencDefineI = 0
    ApplicationLzencDefineLitStart = 0
    while ApplicationLzencDefineI < ApplicationLzencDefineN:
        ApplicationLzencDefineBl, ApplicationLzencDefineBd = (0, 0)
        if ApplicationLzencDefineI + ApplicationLzencDefineMINMATCH <= ApplicationLzencDefineN:
            ApplicationLzencDefineBl, ApplicationLzencDefineBd = ApplicationLzencDoBestMatch(ApplicationLzencDefineData, ApplicationLzencDefineI, ApplicationLzencDefineHead, ApplicationLzencDefinePrev, ApplicationLzencDefineI - ApplicationLzencDefineWINDOW)
        if ApplicationLzencDefineBl >= ApplicationLzencDefineMINMATCH:
            ApplicationLzencDefineGaps.append(ApplicationLzencDefineI - ApplicationLzencDefineLitStart)
            ApplicationLzencDefineMatches.append((ApplicationLzencDefineBd, ApplicationLzencDefineBl))
            ApplicationLzencDefineEnd = ApplicationLzencDefineI + ApplicationLzencDefineBl
            for ApplicationLzencDefineJ in range(ApplicationLzencDefineI, ApplicationLzencDefineEnd):
                if ApplicationLzencDefineJ + ApplicationLzencDefineHASHLEN <= ApplicationLzencDefineN:
                    ApplicationLzencDefineKey = ApplicationLzencDefineData[ApplicationLzencDefineJ:ApplicationLzencDefineJ + ApplicationLzencDefineHASHLEN]
                    ApplicationLzencDefinePrev[ApplicationLzencDefineJ] = ApplicationLzencDefineHead.get(ApplicationLzencDefineKey, -1)
                    ApplicationLzencDefineHead[ApplicationLzencDefineKey] = ApplicationLzencDefineJ
            ApplicationLzencDefineI = ApplicationLzencDefineEnd
            ApplicationLzencDefineLitStart = ApplicationLzencDefineI
        else:
            if ApplicationLzencDefineI + ApplicationLzencDefineHASHLEN <= ApplicationLzencDefineN:
                ApplicationLzencDefineKey = ApplicationLzencDefineData[ApplicationLzencDefineI:ApplicationLzencDefineI + ApplicationLzencDefineHASHLEN]
                ApplicationLzencDefinePrev[ApplicationLzencDefineI] = ApplicationLzencDefineHead.get(ApplicationLzencDefineKey, -1)
                ApplicationLzencDefineHead[ApplicationLzencDefineKey] = ApplicationLzencDefineI
            ApplicationLzencDefineI += 1
    ApplicationLzencDefineOut = bytearray()
    if not ApplicationLzencDefineMatches:
        if ApplicationLzencDefineN <= 3:
            ApplicationLzencDefineOut.append(17 + ApplicationLzencDefineN)
            ApplicationLzencDefineOut += ApplicationLzencDefineData
        else:
            ApplicationLzencDoRun(ApplicationLzencDefineOut, ApplicationLzencDefineN)
            ApplicationLzencDefineOut += ApplicationLzencDefineData
        ApplicationLzencDefineOut += ApplicationLzencDefineEOS
        return bytes(ApplicationLzencDefineOut)
    ApplicationLzencDefineG0 = ApplicationLzencDefineGaps[0]
    if ApplicationLzencDefineG0 <= 3:
        ApplicationLzencDefineOut.append(17 + ApplicationLzencDefineG0)
        ApplicationLzencDefineOut += ApplicationLzencDefineData[:ApplicationLzencDefineG0]
    else:
        ApplicationLzencDoRun(ApplicationLzencDefineOut, ApplicationLzencDefineG0)
        ApplicationLzencDefineOut += ApplicationLzencDefineData[:ApplicationLzencDefineG0]
    if ApplicationLzencDefinePlan is not None:
        ApplicationLzencDefinePlan.append(('run0', 0, ApplicationLzencDefineG0, None, ApplicationLzencDefineG0))
    ApplicationLzencDefinePos = ApplicationLzencDefineG0
    ApplicationLzencDefineAfterRun = True
    for ApplicationLzencDefineIdx, (ApplicationLzencDefineDist, ApplicationLzencDefineLength) in enumerate(ApplicationLzencDefineMatches):
        if ApplicationLzencDefineIdx + 1 < len(ApplicationLzencDefineMatches):
            ApplicationLzencDefineAfter = ApplicationLzencDefineGaps[ApplicationLzencDefineIdx + 1]
        else:
            ApplicationLzencDefineAfter = ApplicationLzencDefineN - ApplicationLzencDefinePos - ApplicationLzencDefineLength
        ApplicationLzencDefineTail = ApplicationLzencDefineAfter if ApplicationLzencDefineAfter <= 3 else 0
        if ApplicationLzencDefinePlan is not None:
            ApplicationLzencDefinePlan.append(('match', ApplicationLzencDefineIdx, ApplicationLzencDefineLength, ApplicationLzencDefineDist, ApplicationLzencDefinePos))
        if ApplicationLzencDefineDist > ApplicationLzencDefinePos:
            raise AssertionError('op %d: dist %d at output %d (len %d, gap %d)' % (ApplicationLzencDefineIdx, ApplicationLzencDefineDist, ApplicationLzencDefinePos, ApplicationLzencDefineLength, ApplicationLzencDefineAfter))
        ApplicationLzencDoMatch(ApplicationLzencDefineOut, ApplicationLzencDefineDist, ApplicationLzencDefineLength, ApplicationLzencDefineTail, ApplicationLzencDefineAllowD=ApplicationLzencDefineAfterRun)
        ApplicationLzencDefinePos += ApplicationLzencDefineLength
        ApplicationLzencDefineAfterRun = False
        if ApplicationLzencDefineTail:
            ApplicationLzencDefineOut += ApplicationLzencDefineData[ApplicationLzencDefinePos:ApplicationLzencDefinePos + ApplicationLzencDefineTail]
            ApplicationLzencDefinePos += ApplicationLzencDefineTail
        elif ApplicationLzencDefineAfter >= 4:
            if ApplicationLzencDefinePlan is not None:
                ApplicationLzencDefinePlan.append(('run', ApplicationLzencDefineIdx, ApplicationLzencDefineAfter, None, ApplicationLzencDefinePos))
            ApplicationLzencDoRun(ApplicationLzencDefineOut, ApplicationLzencDefineAfter)
            ApplicationLzencDefineOut += ApplicationLzencDefineData[ApplicationLzencDefinePos:ApplicationLzencDefinePos + ApplicationLzencDefineAfter]
            ApplicationLzencDefinePos += ApplicationLzencDefineAfter
            ApplicationLzencDefineAfterRun = True
    ApplicationLzencDefineOut += ApplicationLzencDefineEOS
    return bytes(ApplicationLzencDefineOut)
def ApplicationLzencDoMain():
    import lzdec
    for ApplicationLzencDefinePath in sys.argv[1:]:
        ApplicationLzencDefineData = open(ApplicationLzencDefinePath, 'rb').read()
        ApplicationLzencDefineEnc = ApplicationLzencDoCompress(ApplicationLzencDefineData)
        ApplicationLzencDefineDec = lzdec.ApplicationLzdecDoDecompress(ApplicationLzencDefineEnc)
        print('%-50s %8d -> %8d  %s' % (ApplicationLzencDefinePath, len(ApplicationLzencDefineData), len(ApplicationLzencDefineEnc), 'OK' if ApplicationLzencDefineDec == ApplicationLzencDefineData else 'MISMATCH'))
if __name__ == '__main__':
    ApplicationLzencDoMain()
