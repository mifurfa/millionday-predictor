try:
    with open("report.txt", "r", encoding="utf-16") as f:
        print(f.read())
except Exception as e:
    print(e)
    # try utf-8 just in case
    try:
        with open("report.txt", "r", encoding="utf-8") as f:
            print(f.read())
    except:
        pass
