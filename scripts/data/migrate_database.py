import _bootstrap
from database.migrations import migrate

if __name__ == '__main__':
    print(migrate())
