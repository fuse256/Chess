class ManagePlayers:
    def __init__(self,player_one_colour,player_two_colour):
        self.__player_one_colour = player_one_colour
        self.__player_two_colour = player_two_colour
    
    #retrieves player one colour
    def GetPlayerOneColour(self):
        return self.__player_one_colour

    #retrieves player two colour
    def GetPlayerTwoColour(self):
        return self.__player_two_colour
