import unittest
from extract import inspect


def request(*ids):
    return dict(role='assistant',tool_calls=[
        dict(id=i,name='cancel_pending_order',arguments={'order_id':i[0]}) for i in ids])


def reply(i,error=False):
    return dict(role='tool',id=i,error=error,content='Error' if error else '{"order_id":"'+i[0]+'"}')


class TestReceipts(unittest.TestCase):
    def test_mixed_out_of_order(self):
        logs = [request('a1','b1'),reply('b1',True),reply('a1'),request('b2'),reply('b2')]
        x,y = inspect(logs,{})
        self.assertEqual((x['receipts'],x['targets'],x['later_success']),('SE',2,1))

    def test_missing(self):
        x, = inspect([request('a1','a2'),reply('a1')],{})
        self.assertEqual((x['receipts'],x['targets']),('S?',1))

    def test_no_recovery(self):
        x,y = inspect([request('a1','b1'),reply('a1',True),reply('b1'),request('b2'),reply('b2')],{})
        self.assertEqual(x['later_success'],0)
