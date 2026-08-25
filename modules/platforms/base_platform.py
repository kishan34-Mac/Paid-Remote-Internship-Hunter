'''
Base Job Platform Abstract Class
'''

from abc import ABC, abstractmethod

class BaseJobPlatform(ABC):
    def __init__(self, platform_name: str, driver, actions, wait):
        self.platform_name = platform_name
        self.driver = driver
        self.actions = actions
        self.wait = wait

    @abstractmethod
    def login((self) -> bool:
        pass

    @abstractmethod
    def search_and_apply(self, search_terms: list[str], target_count: int, job_category: str = "Internship") -> int:
        '''
        Search for given terms and apply until target_count is reached.
        Returns the number of successful applications.
        '''
        pass
