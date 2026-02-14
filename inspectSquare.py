from constants import RANKS,FILES

class InspectSquare:
    def __init__(self,boardManager):
        self.__boardManager = boardManager
        self.__Board = self.__boardManager.GetBoard()

    #see if a piece is present at a Rank,File
    def CheckForPiece(self,Rank,File):
        if not self.__Board[Rank][File] == None:
            return True
        return False

    #see if an enemy piece is present at a Rank,File
    def CheckForEnemyPiece(self,Rank,File,current_colour):
        if self.CheckForPiece(Rank,File) and self.__Board[Rank][File]._piece_colour != current_colour:
            return True
        return False
    
    #see if a friendly piece is present at a Rank,File
    def CheckForFriendlyPiece(self,Rank,File,current_colour):
        if self.CheckForPiece(Rank,File) and self.__Board[Rank][File]._piece_colour == current_colour:
            return True
        return False

    #checks if a given Rank,File are within the bounds of the board
    def CheckInBounds(self,Rank,File):
        if 0 <= Rank <= RANKS-1 and 0<=File<=FILES-1:
            return True
        return False
