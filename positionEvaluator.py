
#this class is for evaluating the score of a position for the Minimax algorithm
class PositionEvaluator:
    def __init__(self,boardManager,gameState):
        self.__boardManager = boardManager
        self.__Board = self.__boardManager.GetBoard()
        self.__gameState = gameState

    #this method sums up the values of all the squares that all the pieces are on by their respective piece square tables
    def EvaluatePieceSquares(self,current_colour):
        piece_square_count = 0
        for Rank in range(len(self.__Board)):
            Row = self.__Board[Rank]
            for File in range(len(Row)):
                if self.__Board[Rank][File] != None:
                    #valid piece in the Board
                    piece = self.__Board[Rank][File]
                    if piece.GetPieceColour() == current_colour:
                       #for black will be inverted so must specify the flipped version
                       if current_colour == 'B':
                          piece_square = piece.GetBlackPieceSquareTable()
                       else:
                          piece_square = piece.GetWhitePieceSquareTable()
                       #retrieves value of this particular piece being on this square from piece square table
                       value = piece_square[Rank][File]
                       piece_square_count +=value
        return piece_square_count

    #this method returns the overall score of the position which can be used in the Minimax algorithm                
    def EvaluatePosition(self,current_colour,moveManager,getPossibleMoves,inspectSquare,isCheckmate,isDraw):
        #current_colour is the player who's turn it is to move
        #so if white just captured black's piece, current colour here is black
        #if it's checkmate then arbitrarily large/small numbers since checkmate is the best possible outcome must be prioritised
        if isCheckmate == True:
            #current colour is the losing colour thus is black is current colour then high positive score for white
            if current_colour == 'B':
                return 100000
            else:
                return -100000
        elif isDraw == True:
            return 0
        last_move = moveManager.GetLastMove()
        black_score = self.EvaluatePieceSquares('B')
        white_score = self.EvaluatePieceSquares('W')

        #need to subtract the scores here since both scores here are positive and positive scores favour white while negative scores favour black
        piece_square_total = white_score - black_score
        #finds the difference of the material values to find which side it favours
        material_value_total = self.SumMaterial()
        #sum these to get overall total
        overall_total = piece_square_total + material_value_total
        return overall_total
    
    #this method sums all the material values
    def SumMaterial(self):
        material_value_total = 0
        for Rank in range(len(self.__Board)):
            for File in range(len(self.__Board[Rank])):
                if self.__Board[Rank][File] != None:
                    piece =  self.__Board[Rank][File]
                    value = piece.GetValue()
                    #subtracts black's and adding white's to find the final side the material values favour
                    if piece.GetPieceColour() == 'W':
                        material_value_total += value
                    else:
                        material_value_total -=value
        return material_value_total
