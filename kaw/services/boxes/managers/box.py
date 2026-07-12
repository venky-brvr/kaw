from contextlib import closing

from kaw import User
from kaw.models import OpenBoxModel
from kaw.structs import BoxCostType, ShowcaseFilterType
from kaw.tech_tree import TechTree, tech_tree_path

from .manager import Manager


class BoxManager(Manager):
    """Handles world chat related actions."""

    def __init__(
        self,
        user: User,
    ):
        super().__init__(user)
        self.tech_tree = TechTree(tech_tree_path)

    def get_all_boxes(self) -> list:
        """Return a list of all box IDs from the Tech Tree."""
        values = []

        param = f'%"showcase_filter_type":{ShowcaseFilterType.CHESTS.value}%'

        with closing(self.tech_tree.connect()) as conn:
            query = """
                SELECT * FROM counterunit 
                WHERE optionals_json LIKE ?
            """
            res = conn.execute(query, (param,))
            values = res.fetchall()

        return [v["id"] for v in values]

    def filter_free_boxes(self, boxes: list[int]) -> list[int]:
        """Tries its best to filter any non-free boxes from the list of boxes.

        "Free boxes" are not a strict concept within the game. The term "free boxes"
        was awarded by players, and represents boxes that cost gold to open and are rewarded as login bonuses,
        daily quest rewards or special events.

        Browsing through KaW's source code, the tightest definition for a "free box" that
        I could find was a box that meets all of the following conditions:

        1. A box with "COMMON" rarity, as defined within "collection_packs.jet".
        2. A box with a BoxCostType of 3 - gold.
        3. A box that costs 1000 gold to open.

        Unfortunately, 1. is annoying to implement, so we rely on 2. and 3. only.

        I was only able to find one non-standard "free box" that met conditions 2. and 3. -
        the War Baron's Box. This is the special box that awards items for upgrading a Shadofael
        banner. It has a COMMON rarity and it costs 1000 gold to open.

        Luckily, opening War Baron's Boxes is not an issue.

        Args:
            boxes: The list of boxes to filter.

        Returns:
            list: The filtered list of free boxes.
        """
        values = []

        box_type_param = f'%"box_cost_type":{BoxCostType.BOX_COST_BALANCE.value}%'

        with closing(self.tech_tree.connect()) as conn:
            qs = ", ".join("?" * len(boxes))
            res = conn.execute(
                f"""
                    SELECT * FROM counterunit WHERE id in ({qs})
                    AND optionals_json like ?
                    AND optionals_json like '%"box_cost_amount":1000%'
                """,
                (*boxes, box_type_param),
            )
            values = res.fetchall()

        return [v["id"] for v in values]

    def handle_response(self, response: OpenBoxModel) -> None:
        """Handle the response after opening a box.

        Args:
            response: ...
        """
        if not response.reward_items:
            self.log(details="No Box Rewards Found.")
            return

        for item_id, item_data in response.reward_items:
            item = self.tech_tree.get_counterunit(item_id)
            if not item:
                self.log(details=f"Box Reward: Unknown Item {item_id}", item_id=item_id)
                continue
            self.log(details=f"Box Reward: {item_data.item_count} {item.name}")

    def go(self) -> None:
        """Open available free boxes."""
        self.log("Checking for free boxes to open.")
        all_boxes_ids = self.get_all_boxes()
        user_maybe_boxes_ids = [box["id"] for box in self.user.data.inventory["12"]]
        user_boxes = set(user_maybe_boxes_ids) & set(all_boxes_ids)
        user_free_boxes = self.filter_free_boxes(list(user_boxes))

        if not user_free_boxes:
            self.log(details="No free boxes available.")
            return

        for item in self.user.data.inventory["12"]:
            if item["id"] not in user_free_boxes:
                continue
            for _ in range(item["count"]):
                response = self.open_box(item_id=item["id"])
                self.handle_response(response)
                self.sleep_random()

            self.sleep_random()
