import sys


# Variables

a = "you"

IN_1 = input("Tell me your feelings \n\n")

OUT_1 = IN_1.replace("I am", "Why do you say that you are").replace("i am", "Why do you say that you are")
NU = input(f"{OUT_1}?\n")

IN_2 = input("Are these feelings deep?\n")

if IN_2 == "Yes" or IN_2 == "yes":
  IN_3 = input("Is this actually a bad thing?\n")

  if IN_3 == "Yes" or IN_3 == "yes":
    print("Maybe I am not the right person to speak to about this.")
    sys.exit()

  elif IN_3 == "No" or IN_3 == "no":
    print("Well then, I guess that you are cured!")
    sys.exit()

elif IN_2 == "no" or IN_2 == "No":
  print("Then, if they are not deep then maybe you shouldn't be thinking about it so much.")



