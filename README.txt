CAESAR CIPHER TOOLKIT
=====================

A Python terminal application for encrypting, decrypting, and cracking
classical ciphers using the Rich library for coloured output.

Requirements:
  - Python 3.10+
  - Rich library (pip install rich)

Run:
  py cipher.py


CIPHERS INCLUDED
----------------

1. Caesar Cipher
   A substitution cipher where each letter is shifted forward in the
   alphabet by a numeric key (0-25). For example, with a shift of 3,
   A becomes D, B becomes E, and so on.

   Key:     Numeric shift (0-25)
   Encrypt: Shifts each letter forward by the key
   Decrypt: Shifts each letter backward by the key
   Brute-force: Tests all 26 possible shifts and ranks them using
   chi-squared frequency analysis against standard English letter
   frequencies

2. Atbash Cipher
   A substitution cipher where each letter is replaced with its mirror
   in the alphabet. A becomes Z, B becomes Y, C becomes X, etc.

   Key:     None required
   Encrypt: Replaces each letter with its reverse-alphabet counterpart
   Decrypt: Same operation as encryption (symmetric)
   Brute-force: Single fixed result since there is only one possible
   output

3. Rail Fence Cipher
   A transposition cipher that writes the plaintext in a zigzag pattern
   across a number of "rails" (rows), then reads off each rail to
   produce the ciphertext.

   Key:     Number of rails (2+)
   Encrypt: Writes text diagonally down and up across N rails, then
   reads row by row
   Decrypt: Reconstructs the zigzag grid and reads in original order
   Brute-force: Tests every possible rail count (2 to 30) and ranks
   them using English bigram/trigram frequency scoring

4. Columnar Transposition Cipher
   A transposition cipher that writes the plaintext into a grid by
   rows, then reads the columns out in an order determined by the
   alphabetical ranking of the keyword letters.

   Key:     A keyword (e.g. ZEBRA)
   Encrypt: Fills a grid row by row, reads columns in key order
   Decrypt: Places ciphertext into columns by key order, reads row
   by row
   Brute-force: Tests all key lengths (2 to 8) with every possible
   column permutation and ranks them using English bigram/trigram
   frequency scoring


MENU STRUCTURE
--------------

Main Menu
  1. Caesar cipher
  2. Atbash cipher
  3. Rail Fence cipher
  4. Columnar Transposition cipher
  5. Exit

After selecting a cipher, you enter that cipher's operation menu:

Cipher Menu
  1. Encrypt
  2. Decrypt
  3. Brute-force crack
  4. Frequency analysis
  5. Back to cipher select

Selecting 5 returns you to the main menu. Selecting 5 from the main
menu exits the program.


ANALYSIS TOOLS
--------------

Chi-Squared Score
  Used by Caesar brute-force. Compares the letter frequency distribution
  of decrypted text against standard English frequencies. Lower score
  means closer to English.

N-Gram Fitness Score
  Used by Rail Fence and Columnar Transposition brute-force. Scores
  text based on how often common English bigrams (TH, HE, IN, ER, etc.)
  and trigrams (THE, AND, ING, etc.) appear. Higher score means more
  English-like.

Index of Coincidence (IC)
  Shown alongside frequency analysis. Measures how likely it is that
  two randomly chosen letters from the text are the same. English IC
  is approximately 0.0667.

Frequency Analysis Table
  Available for all ciphers. Displays a letter-by-letter breakdown
  showing count, observed percentage, expected English percentage, and
  a visual bar chart for each letter A-Z.
