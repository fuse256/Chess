from queen import Queen
from pawn import Pawn
from king import King
class GameState:
    def __init__(self,boardManager,moveManager,getPossibleMoves,inspectSquare):
        self.__boardManager = boardManager
        self.__moveManager = moveManager
        self.__getPossibleMoves = getPossibleMoves
        self.__inspectSquare = inspectSquare
        self.__Board = self.__boardManager.GetBoard()
        #variable here checks if current position has occurred three times for a draw to occur
        self.__threefold_repetition = False
 
    #used to check the game state, to see if it is an endgame ie if they have a queen that they also have no other pieces
    def CheckForOtherPieces(self,piece_list,white_other_pieces,black_other_pieces):
        if white_other_pieces == True and black_other_pieces == True:
           #if already true they will never  be set  false so exit
           return white_other_pieces,black_other_pieces
        for piece in piece_list:
           if piece.GetPieceColour() == 'W':
               white_other_pieces = True
           else:
               black_other_pieces = True
        return white_other_pieces,black_other_pieces


    def CheckGameState(self): 
       #checking for endgame,midgame to use appropriate king piece square table
       #endgame defined as both sides no queens or every side with a queen has no other pieces(excluding king)
        queen_list = self.__boardManager.GetList('Q')
        if len(queen_list) == 0:
            #no queens - endgame 
            return 'endgame'
        elif 1<= len(queen_list)<=2:
            #need to check for every side with a queen here no other pieces
            white_other_pieces = False
            black_other_pieces = False
            #stores the colours of the queens to see which colour has a queen(s)
            queen_colours = []
            for queen in queen_list:
                colour = queen.GetPieceColour()
                if colour not in queen_colours:
                   queen_colours.append(colour)
            pawn_list = self.__boardManager.GetList('P')
            knight_list = self.__boardManager.GetList('N')
            bishop_list = self.__boardManager.GetList('B')
            rook_list = self.__boardManager.GetList('R')

            white_other_pieces,black_other_pieces = self.CheckForOtherPieces(pawn_list,white_other_pieces,black_other_pieces)
            white_other_pieces,black_other_pieces = self.CheckForOtherPieces(knight_list,white_other_pieces,black_other_pieces)
            white_other_pieces,black_other_pieces = self.CheckForOtherPieces(bishop_list,white_other_pieces,black_other_pieces)
            white_other_pieces,black_other_pieces = self.CheckForOtherPieces(rook_list,white_other_pieces,black_other_pieces)
            #if white has a queen and white has other pieces then midgame
            if 'W' in queen_colours and white_other_pieces == True:
               return 'midgame'
            #if black has a queen and other pieces then midgame
            if 'B' in queen_colours and black_other_pieces == True:
               return 'midgame'
            #if failed all above conditions must be endgame
            return 'endgame'

        else:
            #more than 2 queens I deemed the midgame king piece square table to be safer
            return 'midgame'
            
    #detects if the current board is a checkmate    
    def isCheckmate(self,current_colour):
        moves = []
        isCheckmate = False
        #returns if it's  a check
        isCheck = self.__boardManager.CheckSquareAttacked(current_colour,False,True,self.__getPossibleMoves,self,self.__inspectSquare)
        if isCheck == True:
           isCheckmate = True
           for Rank in range(len(self.__Board)):
               for File in range(len(self.__Board[Rank])):
                   if self.__Board[Rank][File] != None:
                       piece = self.__Board[Rank][File]
                       if piece.GetPieceColour() == current_colour:
                          #2d array of finalrank,finalfile
                          moves = piece.GetValidMoves(current_colour) 
                          for move in moves:
                             if self.ValidInCheckMove(current_colour,File,Rank,move[1],move[0],Queen):
                                 #this means there is a piece with a valid move to play so can't be checkmate
                                 return False
        #if never set to false then no piece has any valid moves and it's a check so checkmate
        return isCheckmate
        #current_colour loses 
        
    def isDraw(self,current_colour,ranFromMinimax=False): 
         #not checkmate if being ran so no use checking for if it's a check, also only checked for the turn of the player it is
         hasPawns = False
         isStalemate = True
         black_pieces = []
         white_pieces = []
         #common draw by insufficient material situations here
         drawStrings = ['K','KB','BK','KN','NK']
         possible_insufficient_material = True
         moveCounter = self.__moveManager.GetMoveCounter()
         #draw by 75 move rule by each player is forced unlike 50 move rule which must be claimed
         if moveCounter >=150:
             return True
         for Rank in range(len(self.__Board)):
               for File in range(len(self.__Board[Rank])):
                   if self.__Board[Rank][File] != None:
                       piece = self.__Board[Rank][File]
                       if isinstance(piece, Pawn):
                         #if pawns on board then can't be insufficient material so skip the code
                         hasPawns = True
                       if possible_insufficient_material == True:
                         if (len(black_pieces)>=3 or len(white_pieces) >=3):
                           #there's no situation of >=3 pieces for either side for draw insufficient material so set to False
                           possible_insufficient_material = False
                         else:
                            #add to list of white, black pieces
                            if piece.GetPieceColour() == 'W':
                              white_pieces.append(piece)
                            else:
                              black_pieces.append(piece)
                       if piece.GetPieceColour() == current_colour:
                          moves = piece.GetValidMoves(current_colour)
                          all_valid_moves = []
                          #gets a list of all legal moves
                          if isStalemate == True:
                             index = 0
                             running_loop = True
                             while index <= len(moves) -1 and running_loop == True:
                                 move = moves[index]
                                 File,Rank,move[1],move[0]
                                 #can just default to queen here as valid in check move if valid for queen is valid for all piece checks
                                 if self.ValidInCheckMove(current_colour,File,Rank,move[1],move[0],Queen):
                                     all_valid_moves.append([move[0],move[1]])
                                     isStalemate = False
                                     running_loop = False
                                 index +=1
                          #if no legal moves, then must be a stalemate and only ran if it's not checkmate so must be draw
         if isStalemate == True:
           return True                  
         #check now for insufficient mating material
         if hasPawns == False and possible_insufficient_material == True:
           #get strings that I can compare to the list of insufficient material draws
           black_draw_string = ''
           white_draw_string = ''
           for piece in black_pieces:
             black_draw_string += piece.GetNotation()
           for piece in white_pieces:
             white_draw_string += piece.GetNotation()
           if black_draw_string in drawStrings and white_draw_string in drawStrings:
             #draw by insufficient material
             if ranFromMinimax == True:
                print('draw by insufficient material')
             return True

         #get list of all board states with the all valid moves added on to each as a list of strings
         boardStates = self.__boardManager.GetBoardStates()
         #get last one 
         current_position = boardStates[-1]
         #now have a string for current board position
         position_occurred_count = 0
         #count occurrences
         for item in boardStates:
             if item == current_position:
                 position_occurred_count +=1
         if position_occurred_count >=3:
             print('It is a possible threefold repetition')
             #now set to true - but this is not a forced draw only a draw if a player claims it so if player clicks draw it ends
             self.__threefold_repetition = True
         else:
             #must set it back to false if no longer the case
             self.__threefold_repetition = False

         return False

    #retrieves three fold repetition possibility
    def GetThreefoldRepetition(self):
        return self.__threefold_repetition

    #this method plays the given move, and sees if it would result in a check. ie currently in check and still in check, or play a move that exposes your king to check all invalid move
    #then undoes the move
    def ValidInCheckMove(self,current_colour,initialfile,initialrank,finalfile,finalrank,toPromote=None): 
        #never called for castling so no need to undo a castle move
        #must store captured piece so it can be recreated
        if self.__Board[finalrank][finalfile] != None: 
            captured_piece = self.__Board[finalrank][finalfile]
        else:
            captured_piece = None
        if isinstance(captured_piece,King):
            return False
        piece = self.__Board[initialrank][initialfile]
        self.__boardManager.RemoveFromList(captured_piece)
        #only check for defaulting to a queen because only ways to escape a check if in a check is
        #capture checking piece, block check or move king, pawn move if valid must be block check and regardless of what you promote to it has same check blocking capabilities
        #run specific pawn promotion and en passant methods which are handled separately, update board within them
        hasPromoted,pawn,promoted = self.__moveManager.PawnPromotion(initialrank,initialfile,finalrank,finalfile,toPromote,current_colour,True,self,captured_piece,True)
        en_passant_captured_piece = self.__moveManager.EnPassantMove(initialrank,initialfile,finalrank,finalfile,captured_piece,True)
        #needs to check if it's a check on the opponent
        if hasPromoted == False and en_passant_captured_piece is None:
            #updates the board if not promotion or en passant
            self.__boardManager.UpdateBoard([initialrank,initialfile],[finalrank,finalfile])
            piece.SetLocation(finalrank,finalfile)
        #sees if it's a check in current position
        isCheck = self.__boardManager.CheckSquareAttacked(current_colour,False,True,self.__getPossibleMoves,self,self.__inspectSquare)
        #undo just played moves
        self.__moveManager.UndoMoves(initialrank,initialfile,finalrank,finalfile,hasPromoted,en_passant_captured_piece,captured_piece,pawn,True,None)
        piece.SetLocation(initialrank,initialfile)
        # if it's a check then it's not a valid move thus return False
        if isCheck == False:
            return True
        else:
            return False
    #method searches specific squares for a pawn giving a check
    def LookForPawnAttacking(self,rank_offset,file_offset,Rank,File,hasPlayedMove,current_colour):
        if self.__inspectSquare.CheckInBounds(Rank+rank_offset,File+file_offset) and isinstance(self.__Board[Rank+rank_offset][File+file_offset],Pawn) and self.__inspectSquare.CheckForEnemyPiece(Rank+rank_offset,File+file_offset,current_colour):
           return True
        return False

    
