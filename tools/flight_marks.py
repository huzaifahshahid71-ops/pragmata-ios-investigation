"""Decode nvn_flight.inc GPU marks; draw records can separate dispatch serials."""
def completion_set(marks, mode):
    if not marks or len(marks) & (len(marks)-1):
        raise ValueError('mark ring size must be a nonzero power of two')
    mask=len(marks)-1
    complete=set()
    for slot,(start,second) in enumerate(marks):
        if not start or start & mask != slot:
            continue
        if mode==1 and 0 < second < start:
            complete.add(second)  # previous dispatch, not previous record
        elif mode==2 and second==start:
            complete.add(start)
    if mode not in (1,2):
        raise ValueError('unsupported GPU marks mode')
    return complete
