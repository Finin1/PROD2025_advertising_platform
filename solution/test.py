from enum import Enum


class GenderEnum(str, Enum):
    male = "MALE"
    female = "FEMALE"


gender = GenderEnum("MALE")
gender_2 = GenderEnum("FEMALE")
str_gender = gender

print(gender == "FEMALE")
