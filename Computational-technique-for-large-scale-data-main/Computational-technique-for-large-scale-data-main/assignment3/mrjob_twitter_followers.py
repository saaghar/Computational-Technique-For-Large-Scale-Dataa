#!/usr/bin/env python3

from mrjob.job import MRJob
from mrjob.step import MRStep

class MRJobTwitterFollowers(MRJob):

    def steps(self):
        return [
            MRStep(mapper=self.mapper1, combiner=self.combiner1, reducer=self.reducer1),
            MRStep(mapper=self.mapper2, reducer=self.reducer2)
        ]

    def mapper1(self, _, line):
        line = line.strip()
        if ':' not in line:
            return

        user_id_string, follows_part = line.split(':', 1)

        try:
            user_id = int(user_id_string)
        except ValueError:
            return

        yield user_id, 0

        follows = follows_part.strip().split()

        for followed_id_str in follows:
            try:
                followed_id = int(followed_id_str)
                yield followed_id, 1
            except ValueError:
                continue

    def combiner1(self, user_id, counts):
        yield user_id, sum(counts)

    def reducer1(self, user_id, counts):
        total_followers = sum(counts)
        yield user_id, total_followers

    def mapper2(self, user_id, follower_count):
        yield None, (user_id, follower_count)

    def reducer2(self, _, user_followers_pairs):
        max_user_id = None
        max_followers_count = -1
        sum_followers = 0
        num_users = 0
        num_zero_followers = 0

        for user_id, num_followers in user_followers_pairs:
            if num_followers > max_followers_count:
                max_followers_count = num_followers
                max_user_id = user_id

            if num_followers == 0:
                num_zero_followers += 1

            sum_followers += num_followers
            num_users += 1

        avg = sum_followers / num_users if num_users > 0 else 0

        print(f"Size Max id  {max_user_id}")
        print(f"Max count {max_followers_count}")
        print(f"# no followers  {num_zero_followers}")
        print(f"Avg. count {avg:.5f}")

if __name__ == '__main__':
    MRJobTwitterFollowers.run()
