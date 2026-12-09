from flask import Flask, request, render_template
import csv
import os

csvFilePath = ""
csvReaderList = list()
keyword = ""
userDict = {}

userIndex = 0
messageIndex = 1

searchSuccessful = False

os.chdir(os.path.dirname(os.path.abspath(__file__)))

# uses Flask integration to connect HTML with Python
app = Flask(__name__)

# regular Flask functions to just go to a website
@app.route('/', methods = ["GET", "POST"])
def index():
    return render_template("index.html")

@app.route('/set-files', methods = ["GET", "POST"])
def setFiles():
    try:
        # if statement needed since the user can either select a csv file or type in the name of a new one to make. This check would
        # only be needed if they select a pre-existing csv file
        if str(request.form.get("csv-file")) != "":
            open(str(request.form.get("csv-file")), "r")

    # if either of the files aren't in the project folder, tell the user to select one that is
    except:
        return render_template("index.html", outcomeCase = "Invalid files: Please choose files in the same folder as the program project")

    # if we reach this point, that means the files are within the project folder and can be used
    else:
        # gets the info from this form in the website
        if request.method=="POST":
            global csvFilePath
            csvFilePath = str(request.form.get("csv-file"))

        # try-except used as a fail-safe in case something goes wrong with the files in the middle of them being set
        try:
            with open(csvFilePath, "r") as csvFile:
                # object to read the csv file
                csvReader = csv.reader(csvFile)

                # skips the headers of the csv file
                # next method: https://stackoverflow.com/questions/14257373/how-to-skip-the-headers-when-processing-a-csv-file-using-python
                next(csvReader, None)
                # object to use the reader as a list
                global csvReaderList
                csvReaderList = list(csvReader)

                # close the file once it's used
                csvFile.close()

                global keyword
                global userDict
                keyword = ""
                userDict = {}

        # if something goes wrong in either opening the files or creating the blocks, reload the home page and say there something
        # went wrong
        except:
            return render_template("index.html", outcomeCase = "Error loading files")
        
        # go to the next page if everything worked correctly
        else:
            return render_template("message_finder.html", userDict = userDict, keyword = keyword)

@app.route('/find-messages', methods = ["GET", "POST"])
def findMessages():
    global csvFilePath
    global csvReaderList
    global keyword
    global userDict
    global searchSuccessful

    # gets the info from this form in the website
    if request.method=="POST":
        if keyword == str(request.form.get("keyword")) and searchSuccessful:
            return render_template("message_finder.html", userDict = userDict, keyword = keyword)
        else:
            keyword = str(request.form.get("keyword")).casefold()

    userDict.clear()

    for row in csvReaderList:
        if userIndex >= len(row) or messageIndex >= len(row):
            continue

        if keyword in row[messageIndex].casefold():
            user = row[userIndex]
            
            userDict.update({user: userDict.get(user, 0) + row[messageIndex].casefold().count(keyword)})

    userDict = dict(sorted(userDict.items(), key=lambda item: item[1], reverse=True))

    searchSuccessful = True

    return render_template("message_finder.html", userDict = userDict, keyword = keyword)

# runs flask so these actions can be done
if __name__ == "__main__":
    app.run()