#!/usr/bin/env python3

from mrjob.job import MRJob
from mrjob.step import MRStep


class MRMineral(MRJob):
    def configure_args(self):
        super(MRMineral, self).configure_args()
        self.add_passthru_arg('-k', type=int, help='Number of top k star systems to display')

    def steps(self):
        return [
            MRStep(mapper=self.mapper,
                   combiner=self.combiner,
                   reducer=self.reducer),
            MRStep(reducer=self.reducer_2)
        ]

    def mapper(self, _, row):
        row_data = row.split(',')
        if row_data[5] == "Mineral value (RU)":
            return  
        
        constelation = row_data[0]
        star = row_data[1]
        
        
        mineral_value = float(row_data[5])

        if star == "Prime":
            star_system = constelation
        else:
            star_system = star + " " + constelation

        yield (star_system, mineral_value)

    def combiner(self, star_system, mineral_values):
        yield (star_system, sum(mineral_values))

    def reducer(self, star_system, mineral_values):
        yield (None, (star_system, sum(mineral_values)))
    
    def reducer_2(self,_, tolal_star_system):
        k = self.options.k
        top_k = []
        for star_system, total_mineral_value in tolal_star_system:
            if len(top_k) < k:
                top_k.append((star_system, total_mineral_value))
            else:
                min_value = min(top_k, key=lambda x: x[1])[1]
                if total_mineral_value > min_value:
                    top_k.remove(min(top_k, key=lambda x: x[1]))
                    top_k.append((star_system, total_mineral_value))
        top_k.sort(key=lambda x: x[1], reverse=True)
        for star_system, total_mineral_value in top_k:
            yield (star_system, total_mineral_value)
        

if __name__ == '__main__':
    MRMineral().run()


