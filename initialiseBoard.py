from boardManagement import BoardManagement
from inspectSquare import InspectSquare
from getPossibleMoves import GetPossibleMoves
from managePlayers import ManagePlayers
from userInterface import UserInterface
from moveManagement import MoveManagement
from gameState import GameState
from pawn import Pawn
from knight import Knight
from bishop import Bishop
from rook import Rook
from queen import Queen
from king import King
from constants import RANKS,FILES


class InitialiseBoard:
    def __init__(self,screen,player_one_colour,player_two_colour,isAI):
        #fill initial board as empty with None
        self.__Board = [[None for File in range(FILES)] for Rank in range(RANKS)]
        self.__boardManager = BoardManagement(self.__Board)
        self.__inspectSquare = InspectSquare(self.__boardManager)
        self.__getPossibleMoves = GetPossibleMoves(self.__inspectSquare,self.__boardManager)
        self.__managePlayers = ManagePlayers(player_one_colour,player_two_colour)
        self.__userInterface = UserInterface(screen,self.__boardManager,self.__managePlayers,isAI,self)
        self.__moveManager = MoveManagement(self.__userInterface,self.__boardManager,self.__inspectSquare,self.__getPossibleMoves)
        self.__gameState = GameState(self.__boardManager,self.__moveManager,self.__getPossibleMoves,self.__inspectSquare)
    
    #retrieve board manager object
    def GetBoardManager(self):
        return self.__boardManager

    #retrieve inspect square object
    def GetInspectSquare(self):
        return self.__inspectSquare

    #retrieve manage players object
    def GetManagePlayers(self):
        return self.__managePlayers

    #retrieve user interface object
    def GetUserInterface(self):
        return self.__userInterface

    #retrieve move manager object
    def GetMoveManager(self):
        return self.__moveManager

    #retrieve get possible moves object
    def GetPossibleMoves(self):
        return self.__getPossibleMoves
    
    #retrieve game state object
    def GetGameState(self):
        return self.__gameState

    #creates the pieces
    def InitialisePiece(self,PieceType,colour,Rank,File):
        pieceType = PieceType(colour,self.__boardManager,self.__inspectSquare,self.__moveManager,self.__getPossibleMoves,self.__gameState,Rank,File)
        self.MakePiece(Rank,File,pieceType)
    
    #creates the piece at specified Rank,File
    def MakePiece(self,Rank,File,piece):
        self.__Board[Rank][File] = piece
    
    #retrieves the Board
    def GetBoard(self):
        return self.__Board

    #create the bottom and top ranks here
    def InitialiseLowerTopRanks(self,Rank):
       # I use this dictionary here so I can use the same below logic for black and white
       RankColourMapping = {
       0 : 'B',
       RANKS-1 : 'W'}
       #create all the pieces for those ranks
       self.InitialisePiece(Rook,RankColourMapping[Rank],Rank,0)
       self.InitialisePiece(Knight,RankColourMapping[Rank],Rank,1)
       self.InitialisePiece(Bishop,RankColourMapping[Rank],Rank,2)
       self.InitialisePiece(Queen,RankColourMapping[Rank],Rank,3)
       self.InitialisePiece(King,RankColourMapping[Rank],Rank,4)
       self.InitialisePiece(Bishop,RankColourMapping[Rank],Rank,5)
       self.InitialisePiece(Knight,RankColourMapping[Rank],Rank,6)
       self.InitialisePiece(Rook,RankColourMapping[Rank],Rank,7)
 
    #Purpose of this method is to specifcally start in a given Chess position to test my AI minimax operation
    def CreateAlternativeBoardState(self,StartingState):
        #a FEN string will be inputted here to then create this board position
        #each rank separated by /, with piece notation and number for number of empty squares in between
        #lowercase piece notation is black, uppercase piece notation is white
        index = 0
        row = 0
        col = 0
        piece_mappings = {
        'p': Pawn,
        'n': Knight,
        'b': Bishop,
        'r': Rook,
        'q': Queen,
        'k': King}
        #r5rk/5p1p/5R2/4B3/8/8/7P/7K w
        while index <= len(StartingState) -1:
            item = StartingState[index]
            if item == '/':
                row += 1
                col = 0
                index +=1
            elif item in '12345678':
                col += int(item)
                index += 1
            else:
                object_to_create = piece_mappings[item.lower()]
                if item.lower() == item:
                    #create black piece
                    self.InitialisePiece(object_to_create,'B',row,col)
                else:
                    self.InitialisePiece(object_to_create,'W',row,col)
                index+=1
                col += 1
        self.__boardManager.SetBoard(self.__Board)      
            
    #creates the initial board with all the pieces present   
    def CreateBoard(self,StartingState=None):
        if not StartingState is None:
            self.CreateAlternativeBoardState(StartingState)
        else:   
            for Rank in range(len(self.__Board)):
                Row = self.__Board[Rank]
                for File in range(len(Row)):
                    #creates all the pawns on their respective locations
                    if Rank == 1:
                       self.InitialisePiece(Pawn,'B',Rank,File)
                    elif Rank == 6:
                       self.InitialisePiece(Pawn,'W',Rank,File)
            #creates the bottom and top ranks
            self.InitialiseLowerTopRanks(0)
            self.InitialiseLowerTopRanks(RANKS-1)
            #set the board as now equal to this initial version
            self.__boardManager.SetBoard(self.__Board)

    def UpdateStartBoard(self,board):
        self.__Board = board
