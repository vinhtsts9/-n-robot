class WorkspaceMapper:
    """
    WorkspaceMapper transforms coordinates from Camera Normalized Space (0.0 to 1.0)
    to Robot Cartesian Space (meters).
    
    Mapping Logic:
    Xr = X_min + X_cam * (X_max - X_min)
    Yr = Y_min + (1 - Y_cam) * (Y_max - Y_min)  # Flip Y for standard Cartesian
    Zr = Z_min + (1 - Z_cam) * (Z_max - Z_min)  # Relative mapping
    """
    def __init__(self, x_range=(-0.5, 0.5), y_range=(-0.5, 0.5), z_range=(0.0, 0.8)):
        self.x_min, self.x_max = x_range
        self.y_min, self.y_max = y_range
        self.z_min, self.z_max = z_range

    def map_to_robot(self, cam_x, cam_y, cam_z=None):
        """
        Maps normalized camera point to robot units (meters).
        
        Math Explanation:
        - X_robot = X_min + normalized_x * Workspace_Width
        - Y_robot = Y_min + (1 - normalized_y) * Workspace_Depth 
          (1 - normalized_y is used because Camera Y=0 is Top, but Robot Y increases upward)
        """
        robot_x = self.x_min + cam_x * (self.x_max - self.x_min)
        robot_y = self.y_min + (1 - cam_y) * (self.y_max - self.y_min)
        
        # Default Z logic: higher Z in camera (closer) means higher Z in workspace
        if cam_z is not None:
            # MediaPipe Z is relative to wrist and often noisy, we might map Z differently later
            # For now, let's treat Z as depth (far to near)
            robot_z = self.z_min + (1 - cam_z) * (self.z_max - self.z_min)
            return robot_x, robot_y, robot_z
            
        return robot_x, robot_y

    def update_bounds(self, x_range=None, y_range=None, z_range=None):
        """
        Calibrate the workspace dynamically.
        """
        if x_range: self.x_min, self.x_max = x_range
        if y_range: self.y_min, self.y_max = y_range
        if z_range: self.z_min, self.z_max = z_range
