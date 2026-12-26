"""Policy fixture, independent of database state or gate code."""
from itertools import product

LAYOUTS = ('inline', 'linked', 'override')
EVENTS = 'PRNUCLZ'


def words():
    return map(''.join, product(EVENTS, repeat=3))


def reason(layout, word):
    if 'C' in word:
        return 'cancelled'
    if 'L' in word:
        return 'closed'
    if layout != 'override' and word.rfind('P') > word.rfind('R'):
        return 'moved'
    return 'valid'
