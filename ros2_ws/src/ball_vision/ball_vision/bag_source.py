from time import monotonic

import rclpy
from rclpy.node import Node
from rclpy.serialization import deserialize_message
from rosbag2_py import ConverterOptions, SequentialReader, StorageFilter, StorageOptions
from sensor_msgs.msg import Image

from .trace import Trace, image_qos, stamp_ns


class BagSource(Node):
    def __init__(self):
        super().__init__("bag_source")
        self.bag = self.declare_parameter("bag", "").value
        fps = self.declare_parameter("fps", 30.0).value
        self.startup_delay = self.declare_parameter("startup_delay_s", 1.0).value
        trace_dir = self.declare_parameter("trace_dir", "").value
        if not self.bag or fps <= 0:
            raise ValueError("Provide a readable bag path and a positive fps.")
        self.reader = None
        self.open_reader()
        self.trace = Trace(trace_dir, "source", ["frame", "stamp_ns"])
        self.publisher = self.create_publisher(Image, "/camera/image_raw", image_qos(10))
        self.frame = 0
        self.frame_interval = max(1, round(fps))
        self.started = False
        self.subscribed_at = None
        self.timer = self.create_timer(1 / fps, self.read_frame)
        self.get_logger().info(f"Bag source started at {fps:g} fps")

    def open_reader(self):
        self.reader = SequentialReader()
        self.reader.open(StorageOptions(uri=self.bag, storage_id="mcap"),
                         ConverterOptions("", ""))
        self.reader.set_filter(StorageFilter(topics=["/camera/image_raw"]))

    def read_frame(self):
        if not self.started:
            if self.publisher.get_subscription_count() == 0:
                return
            if self.subscribed_at is None:
                self.subscribed_at = monotonic()
                return
            if monotonic() - self.subscribed_at < self.startup_delay:
                return
            self.started = True
        if not self.reader.has_next():
            self.timer.cancel()
            self.get_logger().info(f"END_OF_INPUT frames={self.frame}")
            return
        _, data, _ = self.reader.read_next()
        msg = deserialize_message(data, Image)
        self.publisher.publish(msg)
        self.trace.write(self.frame, stamp_ns(msg.header))
        self.frame += 1
        if self.frame % self.frame_interval == 0:
            self.get_logger().info(f"Frame {self.frame}")

    def close(self):
        self.trace.close()


def main():
    rclpy.init()
    node = BagSource()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, rclpy.executors.ExternalShutdownException):
        pass
    finally:
        node.close()
        node.destroy_node()
        rclpy.try_shutdown()
