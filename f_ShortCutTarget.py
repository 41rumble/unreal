import struct
import os

def returnTarget(path) :
    path += '.lnk'
    if os.path.exists(path):
        #path = 'myfile.txt.lnk'
        target = ''

        with open(path, 'rb') as stream:
            content = stream.read()
            # skip first 20 bytes (HeaderSize and LinkCLSID)
            # read the LinkFlags structure (4 bytes)
            lflags = struct.unpack('I', content[0x14:0x18])[0]
            position = 0x18
            # if the HasLinkTargetIDList bit is set then skip the stored IDList
            # structure and header
            if (lflags & 0x01) == 1:
                position = struct.unpack('H', content[0x4C:0x4E])[0] + 0x4E
            last_pos = position
            position += 0x04
            # get how long the file information is (LinkInfoSize)
            length = struct.unpack('I', content[last_pos:position])[0]
            # skip 12 bytes (LinkInfoHeaderSize, LinkInfoFlags, and VolumeIDOffset)
            position += 0x0C
            # go to the LocalBasePath position
            lbpos = struct.unpack('I', content[position:position+0x04])[0]
            position = last_pos + lbpos
            # read the string at the given position of the determined length
            size= (length + last_pos) - position - 0x02 + 1
            temp = struct.unpack('c' * size, content[position:position+size])
            target = ''.join([chr(ord(a)) for a in temp])

            return target.split('\\')[-1]
    else:
        # This is not a link, get dir and do a listdir intead
        tokens = path.split('/')
        parentDir = '/'.join(tokens[0:-1])
        if os.path.exists(parentDir):
            dirContents = os.listdir(parentDir)
            if len(dirContents) > 0:
                dirContents.sort()
                latestVer = dirContents[-1]
                if latestVer.isnumeric():
                    return str(latestVer)
            else:
                return ('Nil')
