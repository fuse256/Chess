from piece import Piece
from pawn import Pawn
from  rook import Rook
class King(Piece):
 
    def __init__(self,piece_colour,boardManager,inspectSquare,moveManager,getPossibleMoves,gameState,Rank,File):
 
        super().__init__(piece_colour)
        self._notation = 'K'
        self._value = 20000
        self.__hasMoved = False
        #need different midgame and endgame piece squares for king since king is better more central in endgame
        self.__white_midgame_piece_square_table = [
                [-30,-40,-40,-50,-50,-40,-40,-30],
                [-30,-40,-40,-50,-50,-40,-40,-30],
                [-30,-40,-40,-50,-50,-40,-40,-30],
                [-30,-40,-40,-50,-50,-40,-40,-30],
                [-20,-30,-30,-40,-40,-30,-30,-20],
                [-10,-20,-20,-20,-20,-20,-20,-10],
                [20, 20,  0,  0,  0,  0, 20, 20],
                [ 20, 30, 10,  0,  0, 10, 30, 20]
            ]
        self.__white_endgame_piece_square_table = [
                [-50,-40,-30,-20,-20,-30,-40,-50],
                [-30,-20,-10,  0,  0,-10,-20,-30],
                [-30,-10, 20, 30, 30, 20,-10,-30],
                [-30,-10, 30, 40, 40, 30,-10,-30],
                [-30,-10, 30, 40, 40, 30,-10,-30],
                [-30,-10, 20, 30, 30, 20,-10,-30],
                [-30,-30,  0,  0,  0,  0,-30,-30],
                [-50,-30,-30,-30,-30,-30,-30,-50]
            ]
        self.__black_midgame_piece_square_table = self.flip_piece_square(self.__white_midgame_piece_square_table)
        self.__black_endgame_piece_square_table = self.flip_piece_square(self.__white_endgame_piece_square_table)
        self.__inspectSquare = inspectSquare
        self.__gameState = gameState
        self.__boardManager = boardManager
        self.__Board = self.__boardManager.GetBoard()
        self._Rank = Rank
        self._File = File
        self.__boardManager = boardManager
        self.__boardManager.AddToList(self)
        self.__moveManager = moveManager
        self.__getPossibleMoves = getPossibleMoves
    #method retrieves the valid moves of the king
    def GetValidMoves(self,current_colour):
        moves = []
        for rank_offset in range(-1,2):
            for file_offset in range(-1,2):
                #loops through all the squares 1 square away from king, diagonally, along rank, along file etc
                if not (rank_offset==0 and file_offset ==0) and self.__inspectSquare.CheckInBounds(self._Rank+rank_offset,self._File+file_offset) and not self.__inspectSquare.CheckForFriendlyPiece(self._Rank+rank_offset,self._File+file_offset,self._piece_colour):
                    moves.append([self._Rank+rank_offset,self._File+file_offset])
        #needed to prevent infinite recursion for opponent's king checking for castling and so on
        if current_colour == self._piece_colour:
            #add any possible castling moves here
            moves = self.Castling(moves,'Kingside',current_colour)
            moves = self.Castling(moves,'Queenside',current_colour)
        return moves

    #retrieve has moved status of king
    def GetHasMoved(self):
        return self.__hasMoved

    #set the has moved status of king
    def SetHasMoved(self,state):
        self.__hasMoved = state

    #retrieve white piece square table
    def GetWhitePieceSquareTable(self):
        gamestate = self.__gameState.CheckGameState()
        if gamestate == 'midgame':
            return self.__white_midgame_piece_square_table
        else: 
            #endgame
            return self.__white_endgame_piece_square_table
      
    #retrieve black piece squara table
    def GetBlackPieceSquareTable(self):
        gamestate = self.__gameState.CheckGameState()
        if gamestate == 'midgame':
            return  self.__black_midgame_piece_square_table
        else: 
            #endgame
            return  self.__black_endgame_piece_square_table
    
    #this method adds on any valid castling moves to the moves list
    def Castling(self,moves,direction,current_colour):
        #sees if it's a check since can't castle if in check
        isCheck = self.__boardManager.CheckSquareAttacked(current_colour,False,True,self.__getPossibleMoves,self.__gameState,self.__inspectSquare)
        target_squares = []
        if direction == 'Kingside':
           initialrookrank,initialrookfile,finalrookrank,finalrookfile = self.__moveManager.GetCastleRookMovement(current_colour,self._File,self._File+2)
        else:
           initialrookrank,initialrookfile,finalrookrank,finalrookfile = self.__moveManager.GetCastleRookMovement(current_colour,self._File,self._File-2)
        rook = self.__Board[initialrookrank][initialrookfile]
        #if not a rook where it should be or it's moved can't castle
        if not isinstance(rook,Rook) or rook.GetHasMoved() == True:
            return moves
        #king cannot have moved already
        if self.__hasMoved == False and not isCheck:
            if direction == 'Kingside':
                for file in range(self._File+1,7):
                    #any piece blocking castling squares can't castle
                    if self.__inspectSquare.CheckForPiece(self._Rank,file):
                        return moves
                    #adding the target squares - squares that the king must move over to castle
                    target_squares.append([self._Rank,file])
            else:
                for file in range(self._File-1,0,-1):
                    #any piece blocking castling squares can't castle
                    if self.__inspectSquare.CheckForPiece(self._Rank,file):
                        return moves
                    #adding the target squares - squares that the king must move over to castle
                    target_squares.append([self._Rank,file])
            for rank in range(len(self.__Board)):
                for file in range(len(self.__Board[rank])):
                    if self.__Board[rank][file] != None:
                       piece_colour = self.__Board[rank][file].GetPieceColour()
                       if piece_colour != self._piece_colour:
                            #enemy piece
                            piece = self.__Board[rank][file]
                            if isinstance(piece,Pawn):
                                if piece_colour == 'W':
                                    offset = -1
                                else:
                                    offset = 1
                                #check if a pawn is attacking the squares the king will need to castle over - if it is then can't castle
                                if [rank+offset,file+1] in target_squares or [rank+offset,file-1] in target_squares:
                                   return moves
                            else:
                               piece_moves = piece.GetValidMoves(current_colour)
                               for move in piece_moves:
                                   if move in target_squares:
                                      #if an enemy piece can attack the target squares then can't castle
                                      return moves
            #add the appropriate castling moves
            if direction == 'Kingside':
                moves.append([self._Rank,self._File+2])
            else:
                moves.append([self._Rank,self._File-2])
        return moves
