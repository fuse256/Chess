
class PlayGame:
 
    def __init__(self,player_one,opponent,player_one_colour,opponent_colour,ai_depth):
 
        self.__player_one = player_one
        self.__opponent = opponent
        self.__player_one_colour = player_one_colour
        self.__opponent_colour = opponent_colour
        self.__ai_depth = ai_depth

    def GameLoop(self,turns,moveManager):
        if turns == -1:
            #if start of game
            #white must go first 
            if self.__player_one_colour == 'W':
                 isCheckmate,current_colour,isDraw,hasResigned = self.__player_one.GetMove(self.__player_one_colour,self.__ai_depth)
                 moveManager.DisplayNotationList(isCheckmate)
            else:
                 isCheckmate,current_colour,isDraw,hasResigned = self.__opponent.GetMove(self.__opponent_colour,self.__ai_depth)
                 moveManager.DisplayNotationList(isCheckmate)
        else:
            #any turn not the first one
            if self.__player_one_colour == 'W':
                #run the opponent's move first here since white will have just gone
                isCheckmate,current_colour,isDraw,hasResigned = self.__opponent.GetMove(self.__opponent_colour,self.__ai_depth)
                moveManager.DisplayNotationList(isCheckmate)
                #don't run next move if game over
                if isCheckmate == False and isDraw == False and hasResigned == False:
                   #then run player one move to let it go back to here do moves in correct order
                   isCheckmate,current_colour,isDraw,hasResigned = self.__player_one.GetMove(self.__player_one_colour,self.__ai_depth)
                   moveManager.DisplayNotationList(isCheckmate)
            else:
                #opponent went first so player one here then opponent
                isCheckmate,current_colour,isDraw,hasResigned = self.__player_one.GetMove(self.__player_one_colour,self.__ai_depth)
                moveManager.DisplayNotationList(isCheckmate)
                if isCheckmate == False and isDraw == False and hasResigned == False:
                   isCheckmate,current_colour,isDraw,hasResigned = self.__opponent.GetMove(self.__opponent_colour,self.__ai_depth)
                   moveManager.DisplayNotationList(isCheckmate)
        #print appropriate end of game outputs and proceed to end screen
        if isCheckmate == True:
           print('Checkmate!')
        if hasResigned == True:
            print(f'{current_colour} has resigned!')
        if isDraw == True:
           print('Draw!')
        return isCheckmate,current_colour,isDraw,hasResigned