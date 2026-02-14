import copy

class Stack:
    def __init__(self,inputted_list):
        self.__stack = inputted_list

    def Push(self,item):
        self.__stack.append(item)

    def IsEmpty(self):
        if len(self.__stack) == 0:
            return True
        return False

    def Peek(self):
        return self.__stack[-1]

    def Pop(self):
        self.__stack.pop()

    def GetStackCopy(self):
        return copy.deepcopy(self.__stack)

    


   





