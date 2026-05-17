 #!/usr/bin/env python3

from mrjob.job import MRJob
from mrjob.step import MRStep

class MRJobTwitterFollows(MRJob):
    # The final (key,value) pairs returned by the class should be
    # 
    # yield ('most followed id', ???)
    # yield ('most followed', ???)
    # yield ('average followed', ???)
    # yield ('count follows no-one', ???)
    #
    # You will, of course, need to replace ??? with a suitable expression

    def steps(self):
        return [
            MRStep(
                mapper=self.mapper1,
                reducer=self.reducer1,
            ),
            MRStep(
                mapper=self.mapper2,
                reducer=self.reducer2,
            ),
        ]
    
    def mapper1(self, _, line):
        line = line.strip()
        if ':' not in line:
            return

        user_id_string, followers_part = line.split(':', 1)

        try:
            user_id = int(user_id_string)
        except ValueError:
            return

        followers = followers_part.split()
        num_followers = len(followers)

        yield user_id, num_followers

    def reducer1(self, user_id, counts):
        yield user_id, sum(counts)

    def mapper2(self, user_id, total_follows):
        yield None, (user_id, total_follows)

    def reducer2(self, _, user_follow_pairs):
        max_user_id = None
        max_follow_count = -1

        sum_follows = 0
        num_users = 0
        num_zero_users = 0

        for user_id, num_follows in user_follow_pairs:
            if num_follows > max_follow_count:
                max_follow_count = num_follows
                max_user_id = user_id

            if num_follows == 0:
                num_zero_users += 1

            sum_follows += num_follows
            num_users += 1

        average_follows = sum_follows / num_users if num_users > 0 else 0


        yield ('most followed id', max_user_id)
        yield ('most followed', max_follow_count)
        yield ('average followed', average_follows)
        yield ('count follows no-one', num_zero_users)

if __name__ == '__main__':
    MRJobTwitterFollows.run()
