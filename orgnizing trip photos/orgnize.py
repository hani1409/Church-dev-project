import os
import time
import datetime
import shutil


def main():
    currentRootPath = r'C:\Users\haniz\Desktop\Egypt\Go Pro'
    newRoot = r'C:\Users\haniz\Desktop\Egypt'
    files = list(os.walk(currentRootPath))
    for fileName in files[0][2]:
        print(fileName)
    
        path = currentRootPath + r'/'+ fileName

        # Get last modified date
        ti_m = os.path.getmtime(path)
        ti_c = os.path.getctime(path)
        timeToUse = ti_c if ti_c < ti_m else ti_m
        # timeToUse = time.ctime(timeToUse)

        # Figure out new dir
        newFolderName = str(datetime.datetime.fromtimestamp(timeToUse).date())
        newFolderPath = newRoot + r'/' + newFolderName

        # Create new folder
        if not os.path.exists(newFolderPath):
            os.mkdir(newFolderPath)

        # Copy file to new path
        shutil.copyfile(path, newFolderPath+r'/'+fileName)

if __name__ == "__main__": 
    main()
    