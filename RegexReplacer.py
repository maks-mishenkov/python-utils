import os
import re
import argparse

DEFAULT_ENCODING = 'utf-8'

argsParser = argparse.ArgumentParser(description=
                                    'This util performs the following operations:\n'+
                                    '(1) Reads lines from source file.\n'+
                                    '(2) For each line:\n'+
                                    '(2.1) Parses data by regular expression, stored in source pattern file.\n'+
                                    '(2.2) Reads target pattern from the target pattern file.\n'+
                                    '(2.3) Replaces fields in target pattern by the groups, found by regular expression.\n'+
                                    '(2.4) Writes filled target pattern to target file.\n'+
                                    'Usage rules:\n'+
                                    '(1) Fields in target pattern must be quoted by curly braces. Example: {myField}.'+
                                    '(2) Groups names in regular expression must be marked as \'?P\'. Example: \'(?P<myField>.{1,})\'.')

argsParser.add_argument('--sourceFile', required=True)
argsParser.add_argument('--targetFile', required=True)
argsParser.add_argument('--sourcePatternFile', required=True)
argsParser.add_argument('--targetPatternFile', required=True)
args = argsParser.parse_args()

sourceFilePath = args.sourceFile
targetFilePath = args.targetFile
sourcePatternFilePath = args.sourcePatternFile
targetPatternFilePath = args.targetPatternFile

def ReadFileToString(filePath, fileTypeDescription):
    try:
        with open(filePath, 'r', encoding=DEFAULT_ENCODING) as file:
            return file.read()
    except Exception as ex:
        errorMessage = f'Error occurred during {fileTypeDescription} reading: {ex}'
        raise Exception(errorMessage)

try:
    sourcePattern = ReadFileToString(sourcePatternFilePath, 'source pattern')
    targetPattern = ReadFileToString(targetPatternFilePath, 'target pattern')
    sourceRegex = re.compile(sourcePattern)

    if not os.path.exists(sourceFilePath):
        raise Exception('Error occurred during source reading: file does not exist')

    matchesCount = 0

    with open(targetFilePath, 'w', encoding=DEFAULT_ENCODING) as targetFile:
        with open(sourceFilePath, 'r', encoding=DEFAULT_ENCODING) as sourceFile:
            for sourceLineNumber, sourceLine in enumerate(sourceFile, 1):
                match = sourceRegex.match(sourceLine)

                if not match:
                    continue

                matchesCount = matchesCount + 1
                matchGroups = match.groupdict()
                targetText = targetPattern

                for matchGroupKey in matchGroups.keys():
                    targetGroup = f'{{{matchGroupKey}}}'
                    targetGroupValue = matchGroups.get(matchGroupKey)
                    targetText = targetText.replace(targetGroup, targetGroupValue)

                targetFile.write(f'{targetText}\n')

    print(f'Success! Processed matches: {matchesCount}')
except Exception as ex:
    errorMessage = f'Error occurred during replacing: {ex}'
    print(errorMessage)
