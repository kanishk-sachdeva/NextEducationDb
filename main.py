import json
import os
from flask import Flask, render_template, request,redirect,flash

app = Flask(__name__,template_folder='templates')

# Firebase service account credentials come from a JSON key file referenced by env var.
with open(os.environ["GOOGLE_APPLICATION_CREDENTIALS"]) as _cred_file:
    data = json.load(_cred_file)


import string
import random

N = 7

import os, firebase_admin,pymongo
from firebase_admin import credentials,storage

cred = credentials.Certificate(data)
firebase_admin.initialize_app(cred,{
    'storageBucket': 'sachdevadb1.appspot.com/'
})

bucket = storage.bucket("sachdevadb1.appspot.com")

myclient = pymongo.MongoClient(os.environ["MONGO_URI"])
mydb = myclient["students"]["certificates"]

@app.route('/')
def home():
    return redirect('/getuser')

@app.route('/adminupload')
def update_user():
    return render_template('adminupload.html')

@app.route('/secureupload', methods=['GET', 'POST'])
def secure_upload():
    if request.method == 'POST':

        if request.form.get('adminid', "") == "9988591098":
            studentphotorequest = request.files['studentphoto']

            studentname = request.form.get("studentname", "")
            studentfathername = request.form.get("studentfathername", "")
            studentmothername = request.form.get("studentmothername", "")
            coursename = request.form.get("coursename", "")
            studentdob = request.form.get("studentdob", "")
            coursestartdate = request.form.get("coursestartdate", "")
            courseduration = request.form.get("courseduration", "")
            obtainedmarks = request.form.get("obtainedmarks", "")
            studentid = request.form.get("studentid", "")

            res = ''.join(random.choices(string.ascii_uppercase +
                                         string.digits, k=N))
            filexte = studentphotorequest.filename[-12:]
            filexte = filexte.replace(" ", "")
            blob = bucket.blob(str(res) + filexte)
            blob.upload_from_file(studentphotorequest)
            blob.make_public()
            photopublicurl = blob.public_url

            post_data = {
                "studentid": "{}".format(studentid),
                "studentphoto": "{}".format(photopublicurl),
                "studentname": "{}".format(studentname),
                "studentfathername": "{}".format(studentfathername),
                "studentmothername": "{}".format(studentmothername),
                "studentdob": "{}".format(studentdob),
                "coursename": "{}".format(coursename),
                "coursestartdate": "{}".format(coursestartdate),
                "courseduration": "{}".format(courseduration),
                "obtainedmarks": "{}".format(obtainedmarks),
            }

            myquery = {"studentid": studentid}
            mydoc = mydb.find_one(myquery)

            # newvalues1 = {"$set": {"image_link": blob.public_url}}
            newvalues1 = {"$set": post_data}

            if mydoc == None:
                h = mydb.insert_one(post_data)
                mongoid = h.inserted_id


            else:
                y = mydb.update_one(myquery, newvalues1)
                mongoid = mydoc.get('_id')

            mongoid = str(mongoid)

            errormsg = [{
                'alertcode': 'success',
                'mongoid': mongoid,
                'backlink': '/adminupload',
                'returnbacktext': 'Return Back and Upload new Userdata',
                'alerth1': 'Data has been successfully uploaded/updated to database with id : ' + mongoid,
                'alertp': 'Certificate Successfully created/updated with following Credentials and share it with your student Student id : ' + studentid + ' and Password(DOB) : ' + studentdob,
                'alertheading': 'Successfully Uploaded the Student Certificate with Roll number ' + studentid,
            }]

            return render_template('alertpage.html', data=errormsg)

        else:
            errormsg = [{
                'alertcode': 'danger',
                'backlink': '/adminupload',
                'returnbacktext': 'Return Back and Try Again !!',
                'alerth1': '',
                'alertp': 'Please contact admin of this website to recheck your admin id once again.',
                'alertheading': 'Error ! Admin Id was wrong',
            }]
            return render_template('alertpage.html', data=errormsg)







    else:
        return redirect('https://nexteducationfdk.com', code=302)


@app.route('/getuser', methods=['GET', 'POST'])
def get_user():

    if request.method == 'POST':
        studentid = request.form.get("studentid","")
        studentpass = request.form.get("studentpassword","")

        myquery = {"studentid": studentid}
        mydoc = mydb.find_one(myquery)

        if mydoc != None:
            if str(mydoc.get('studentdob')).lower() == str(studentpass).lower():
                data = [{
                    'studentphoto': mydoc.get('studentphoto'),
                    'studentid': mydoc.get('studentid'),
                    'studentname': mydoc.get('studentname'),
                    'studentfathername': mydoc.get('studentfathername'),
                    'studentmothername': mydoc.get('studentmothername'),
                    'coursename': mydoc.get('coursename'),
                    'courseduration': mydoc.get('courseduration'),
                    'coursestartdate': mydoc.get('coursestartdate'),
                    'obtainedmarks': mydoc.get('obtainedmarks'),
                }]

                return render_template('studentdata.html', data=data)

            else:
                data = [{
                    'errorstatus': 'Oops ! Your Password means DOB is wrong ! Try again',
                }]
                return render_template('studentdata.html', data1=data)



        else:
            data = [{
                'errorstatus': 'No Student found with this Student id !!',
            }]
            return render_template('studentdata.html', data1=data)




    else:
        return render_template('studentdata.html')

@app.route('/all', methods=['GET', 'POST'])
def all_users():
    if request.method == "POST":
        passcode = request.form.get("passcode","")
        if passcode == "9988591098":
            users = []
            cursor = mydb.find({})
            n = 0
            for document in cursor:
                student = {}
                n = n + 1
                student['id'] = "{}".format(n)
                student['studentid'] = document.get("studentid")
                student['studentphoto'] = document.get("studentphoto")
                student['studentname'] = document.get("studentname")
                student['studentfathername'] = document.get("studentfathername")
                student['studentmothername'] = document.get("studentmothername")
                student['studentdob'] = document.get("studentdob")
                student['coursename'] = document.get("coursename")
                student['coursestartdate'] = document.get("coursestartdate")
                student['courseduration'] = document.get("courseduration")
                student['obtainedmarks'] = document.get("obtainedmarks")

                users.append(student)
            return render_template('allusers.html', users=users, login=[{}])
        else:
            return render_template('allusers.html', signin=[{}], error=[{}])

    else:
        return render_template('allusers.html', signin=[{}])

if __name__ == '__main__':
    app.run()
