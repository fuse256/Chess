from constants import RANKS,FILES,FILE_LETTERS

class ChessMoveNotation:
    def __init__(self,move_list,isCheckmate):
        #in form [[initialrank,initialfile,finalrank,finalfile,isCheck,isCapture,pieceNotation,otherPieceMoves]]
        self.__move_list = move_list
        self.__notation_list = []
        self.__isCheckmate = isCheckmate
    
    #this method converts the specific board row and col values into actual letter files and number 1-8 for ranks
    def ConvertRanksAndFiles(self,initialrank,initialfile,finalrank,finalfile):
        initial_rank_notation = RANKS-initialrank
        final_rank_notation = FILES-finalrank
        #index will correpond to the files
        initial_file_notation = FILE_LETTERS[initialfile]
        final_file_notation = FILE_LETTERS[finalfile]
        return initial_rank_notation,initial_file_notation,final_rank_notation,final_file_notation
      
    def CreateChessMoveNotation(self):
      for index in range(len(self.__move_list)):
        move = self.__move_list[index]
        initialrank = move[0]
        initialfile = move[1]
        finalrank = move[2]
        finalfile = move[3]
        isCheck = move[4]
        isCapture = move[5]
        pieceNotation = move[6]
        #following is a 2d array for all pieces of the same type [initialrank,initialfile] that can make same move
        otherPieceMoves = move[7]
        current_notation = ''
        initial_rank_notation,initial_file_notation,final_rank_notation,final_file_notation = self.ConvertRanksAndFiles(initialrank,initialfile,finalrank,finalfile)
        #castling move is this specific notation
        if finalfile == initialfile+2 and pieceNotation == 'K':
          #kingside
          current_notation = '0-0'
        elif finalfile == initialfile-2 and pieceNotation == 'K':
          #queenside
          current_notation = '0-0-0'
        else:
            if pieceNotation != 'P':
              #pawns by convention don't have their notation at the start of the move
              current_notation += pieceNotation
            #now checking to see if any other pieces of same type could've made same move 
            #thus must add rank or file or both if necessary to uniquely specify initial piece
            if len(otherPieceMoves) != 0:
               RankUnique = True
               FileUnique = True
               for move in otherPieceMoves:
                 other_piece_rank = move[0]
                 other_piece_file = move[1]
                 if initialrank == other_piece_rank:
                   RankUnique = False
                 if initialfile == other_piece_file:
                   FileUnique = False
               if FileUnique == True:
                 current_notation += initial_file_notation
               elif RankUnique == True:
                 current_notation += str(initial_rank_notation)
               else:
                 #could be more than 2 pieces of same type that can all make same move thus specify initial square
                 current_notation += (str(initial_rank_notation) + initial_file_notation)
                 
            if isCapture == True:
               if pieceNotation == 'P':
                 #add initial file for pawn capture is convention
                 current_notation += initial_file_notation
               #capture notation
               current_notation += 'x'
            #now add final square
            current_notation += (str(final_file_notation) + str(final_rank_notation))
            
            if index == (len(self.__move_list) -1) and self.__isCheckmate == True:
              #checkmate symbol
              current_notation += '#'
            elif isCheck:
              #check symbol added to end
              current_notation += '+'
        #add to notation list
        self.__notation_list.append(current_notation)
     
    #retrieve the full chess move notation list
    def GetChessMoveNotation(self):
      return self.__notation_list
