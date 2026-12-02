import tkinter as tk
from tkinter import messagebox, ttk, Listbox
import json
import os
import matplotlib.pyplot as plt
import datetime

# Expense Class to represent individual expenses
class Expense:
	def __init__(self, date=None, description=None, amount=None, category=None):
		self.description = description
		self.amount = float(amount)
		self.category = category
		self.date = date

	def __repr__(self):
		return f"{self.date } {self.description}: ${self.amount:.2f} [{self.category}]"

class FinanceManagerApp:
	def __init__(self, root):
		self.root = root
		self.root.title("Personal Finance Manager")
		self.expenses = []
		self.load_data()

		self.deleted_expenses = []
		
		self.setup_ui()
		self.display_all_expenses()

		#update makes sure you have the actual window size as displayed, not the original window size before adding data
		self.root.update()
		
		#get the window width and height
		myWindowWidth = self.root.winfo_width()
		myWindowHeight = self.root.winfo_height()

		#this makes sure the minimum window size is what the window initially appears as,
		#so as entries are removed/added, the minimum window size reflects that
		self.root.minsize(myWindowWidth,myWindowHeight)

		#this allows the window to only be resized vertically, not horizontally. 
		#it's a bit of a hack, but realistically, vertically is the only direction
		#one might need to resize it.
		self.root.resizable(False, True)

	#called when edit categories window is closed
	def onWindowClose(self,myCategories):
		#get the categories from the edit window
		options = myCategories
		#reload the combobox with the new categories
		self.category_combobox['values'] = options
		#write the "new" options to the json file
		with open("categories.json", "w") as newData:
			json.dump(options, newData)
		self.edit_catwindow.destroy()

	def setup_ui(self):
		#function to sort the treeview by column when clicking on heading
		def sort_treeview(tree, col, descending):
			myData = [(tree.set(item, col), item) for item in tree.get_children('')]
			myData.sort(reverse=descending)
			for index, (val, item) in enumerate(myData):
				tree.move(item, '', index)
			tree.heading(col, command=lambda: sort_treeview(tree, col, not descending))

		#var for right side padding
		rightPad = 20
		ui_row = 0

		#this only allows the bottom button row to actually move with the window when resized vertically.
		#doing this in python is quite kludgy
		self.root.rowconfigure(6,weight=1)

		#the sticky param aligns within the grid, in this case, right-aligned 
		#the padx sets 0 pixels of left padding and 20 pixels of right padding
		#so there's some space between the lable and the entry field
		tk.Label(self.root, text="Description:").grid(row=ui_row, column=0, sticky=tk.E, padx=(0,rightPad))
		self.description_entry = tk.Entry(self.root,bd=1)
		
		#this left-aligns the entry field in the grid column
		self.description_entry.grid(row=ui_row, column=1, sticky=tk.W)

		ui_row = self.increment_ui_row(ui_row)
		tk.Label(self.root, text="Amount:").grid(row=ui_row, column=0, sticky=tk.E, padx=(0,rightPad))
		self.amount_entry = tk.Entry(self.root,bd=1)
		self.amount_entry.grid(row=ui_row, column=1, sticky=tk.W)

		ui_row = self.increment_ui_row(ui_row)
		tk.Label(self.root, text="Category:").grid(row=ui_row, column=0, sticky=tk.E, padx=(0,rightPad))
		

		#we're going to use options to (re)load the combobox, so making options global simplifies a lot
		#global options 

		# #load options as json data so we can add to them
		# #if there's no existing file, use a default list
		# if os.path.exists("categories.json"):
		# 	with open("categories.json", "r") as catfile:
		# 		options = json.load(catfile)
		# else:
		# 	#default options if no file. 
		# 	#we only create/append the file if a category is added. if they never need anything
		# 	#but the defaults, then there's no point in creating the file
		# 	options = ["Food", "Rent", "Utilities", "Entertainment", "Other"]

		global options

		#load options as json data so we can add to them
		#if there's no existing file, use a default list
		if os.path.exists("categories.json"):
			with open("categories.json", "r") as catfile:
				options = json.load(catfile)
		else:
			#default options if no file. 
			#we only create/append the file if a category is added. if they never need anything
			#but the defaults, then there's no point in creating the file
			options = ["Food", "Rent", "Utilities", "Entertainment", "Other"]

		#we load the combobox from options
		self.category_combobox = ttk.Combobox(self.root,values=options)		
		self.category_combobox.grid(row=ui_row, column=1, sticky=tk.W)

		# Date columns
		ui_row = self.increment_ui_row(ui_row)
		tk.Label(self.root, text="Date:").grid(row=ui_row, column=0, sticky=tk.E, padx=(0,rightPad))
		self.date_entry = tk.Entry(self.root,bd=1)
		self.date_entry.grid(row=ui_row, column=1, sticky=tk.W)

		ui_row = self.increment_ui_row(ui_row)
		add_button = tk.Button(self.root, text="Add Expense", command=self.add_expense)
		add_button.grid(row=ui_row, column=1, sticky=tk.W)

		#this binds the add e1xpenses button to the enter key
		root.bind('<Return>', (lambda e, add_button=add_button: add_button.invoke()))

		self.edit_button = tk.Button(self.root, text="Edit Expense", command=self.edit_expense, state=tk.DISABLED)
		self.edit_button.grid(row=ui_row, column=0, sticky=tk.E, padx=(0,rightPad))

		ui_row = self.increment_ui_row(ui_row)
		# add's delete button, start with it disabled
		self.delete_button = tk.Button(self.root, text="Delete Expense(s)", command=self.delete_expense, state=tk.DISABLED)
		self.delete_button.grid(row=ui_row, column=1, sticky=tk.W, padx=(0,rightPad))

		#add restore button, start with it disabled
		self.restore_button = tk.Button(self.root, text="Restore Expense", command=self.restore_expense, state=tk.DISABLED)
		self.restore_button.grid(row=ui_row, column=0, sticky=tk.E, padx=(0,rightPad))

		ui_row = self.increment_ui_row(ui_row)
		self.tree = ttk.Treeview(self.root, columns=("Date", "Description", "Amount", "Category"), show="headings")
		#create headings and attach them to the sort_treeview function that allows for the expenses to be sorted
		#by clicking on the column headings
		self.tree.heading("Date", text="Date", command=lambda: sort_treeview(self.tree, "Date", False))
		self.tree.heading("Description", text="Description", command=lambda: sort_treeview(self.tree, "Description", False))
		self.tree.heading("Amount", text="Amount", command=lambda: sort_treeview(self.tree, "Amount", False))
		self.tree.heading("Category", text="Category", command=lambda: sort_treeview(self.tree, "Category", False))
		self.tree.grid(row=ui_row, column=0, columnspan=2)
		self.tree.bind('<<TreeviewSelect>>', self.on_tree_select)
		self.tree.bind('<Double-1>', self.edit_expense)

		#the sticky param for these buttons manages both L/R and up/down positioning
		#the pady keeps them in the same place relative to the window bottom during resizing
		ui_row = self.increment_ui_row(ui_row)
		self.summary_button = tk.Button(self.root, text="Show Summary", command=self.show_summary)
		self.summary_button.grid(row=ui_row, column=0, sticky=tk.SE, padx=(0,rightPad), pady=(0,10))

		self.visualize_button = tk.Button(self.root, text="Visualize Spending", command=self.visualize_spending)
		self.visualize_button.grid(row=ui_row, column=1, sticky=tk.SW, pady=(0,10))

		self.editcategory_button = tk.Button(self.root, text="Edit Categories", command=self.edit_categories)
		self.editcategory_button.grid(row=ui_row,column=2,sticky=tk.SE,pady=(0,10),padx=(0,10))

		self.update_button_states()

	def increment_ui_row(self, ui_row):
		#returns next row in ui to minimize manual increments
		ui_row = ui_row + 1
		return ui_row

	def add_expense(self):
		description = self.description_entry.get()
		amount = self.amount_entry.get()
		category = self.category_combobox.get()
		date = self.validate_date(self.date_entry.get())

		if date is None:
			return

		#check to see if entry exists in options
		entryExists = any(entry == category for entry in options)

		#if not, add it to the list
		if not entryExists:
			options.append(category)
			#update combobox list
			self.category_combobox['values'] = options
			#update categories file after adding. This way, the new categories survive app relaunch
			#we don't care if it's there or not. if it's not there, we just write whatever is in options
			with open("categories.json", "w") as newData:
				json.dump(options, newData)

		if not description or not amount or not category:
			messagebox.showerror("Error", "All fields must be filled out.")
			return

		try:
			amount = float(amount)
		except ValueError:
			messagebox.showerror("Error", "Amount must be a number.")
			return

		if amount <= 0:
			messagebox.showerror("Error", "Amount must be greater than zero.")
			return

		expense = Expense(date, description, amount, category)
		self.expenses.append(expense)
		self.tree.insert('', tk.END, values=(date, description, f"${amount:.2f}", category))
		self.description_entry.delete(0, tk.END)
		self.amount_entry.delete(0, tk.END)
		self.date_entry.delete(0, tk.END)
		self.save_data()
		self.update_button_states()

	def edit_categories(self, event=None):

		def onAddCategoryWindowCLose(self): {
			#we don't need to pass data from the add window, we need to force
			#a refresh of the main category window on close

		}

		#delete the selected item and rebuild the list
		def delete_Listbox_selection():
			selected_index = int(lb.curselection()[0])
			selected_item = lb.get(selected_index)
			lbLastItem = lb.size() - 1
			#if selected_index:
			categories.remove(selected_item)
			lb.delete(0,lbLastItem)
			for category in categories:
				lb.insert(tk.END, category)

		#enables the delete button when a category is selected
		def onselect(event):
			self.edit_catwindow.delete_button.config(state="normal")

		def addCategory():
			def addEntry():
				#get new category to add
				newCategory = self.newCategory.get()

				#check for blank entry
				if not newCategory:
					messagebox.showerror("showerror","You cannot add a blank category!")
				else:
					#actual category in box
					#append new category to end of category list
					categories.append(newCategory)

					#blank listbox
					lb.delete(0,tk.END)

					#rebuild with new category
					lb.insert(0,*categories)

					#update listbox height to show new category when added!!!!
					lb.config(height=lb.size())
				

				
			self.add_categorywindow = tk.Toplevel(self.edit_catwindow)
			self.add_categorywindow.title("Add Category")
			self.add_categorywindow.transient(self.edit_catwindow)
			self.add_categorywindow.wait_visibility()
			self.add_categorywindow.update()
			self.add_categorywindow.grab_set()
			self.add_categorywindow.resizable(False,False)

			self.addCatLabel = tk.Label(self.add_categorywindow,text="Enter Category")
			self.addCatLabel.grid(row=0,column=0)

			self.newCategory = tk.Entry(self.add_categorywindow,bd=1)
			self.newCategory.grid(row=1,column=0)
			#this way we don't have to click to start typing
			self.newCategory.focus_set()

			self.saveEntry = tk.Button(self.add_categorywindow,command=addEntry, text="Save Category",activeforeground='#104e8b', activebackground='red')
			self.saveEntry.grid(row=2,column=0)
			#this lets us use the enter key in the add category window. you have to bind the button within the child
			#window for this to work
			self.add_categorywindow.bind('<Return>', (lambda e, saveEntry=self.saveEntry: saveEntry.invoke()))
		cat_row = 0

		#create the child window
		self.edit_catwindow = tk.Toplevel(self.root)
		self.edit_catwindow.title("Edit Cateogories")
		self.edit_catwindow.transient(self.root)
		

		#load categories or use default if no file found
		if os.path.exists("categories.json"):
			with open("categories.json", "r") as catfile:
						categories = json.load(catfile)
		else:
			#default options if no file. 
			#we only create/append the file if a category is added. if they never need anything
			#but the defaults, then there's no point in creating the file
			categories = ["Food", "Rent", "Utilities", "Entertainment", "Other"]

		#build and display the listbox
		lb = Listbox(self.edit_catwindow, selectmode=tk.SINGLE, listvariable=categories, height=len(categories),width=25)
		lb.grid(row=cat_row,column=0)

		#better way to load data
		lb.insert(0,*categories)

		#bind the selection event
		lb.bind('<<ListboxSelect>>', onselect)
		
		self.edit_catwindow.wait_visibility()
		self.edit_catwindow.update()
		self.edit_catwindow.grab_set()
		#allow the window to be resized vertically
		self.edit_catwindow.resizable(False,True)

		#add the delete button
		cat_row = self.increment_ui_row(cat_row)
		# add's delete button, start with it disabled
		self.edit_catwindow.delete_button = tk.Button(self.edit_catwindow, command=delete_Listbox_selection, text="Delete Category", state=tk.DISABLED)
		self.edit_catwindow.delete_button.grid(row=cat_row, column=0, sticky=tk.SW, padx=(0,20))

		#add "add"button
		self.edit_catwindow.add_button = tk.Button(self.edit_catwindow, command=addCategory, text="Add Category", state=tk.NORMAL)
		self.edit_catwindow.add_button.grid(row=cat_row, column=0, sticky=tk.SE, padx=(140,0))

		#making sure we can't minimize this window poorly
		self.edit_catwindow.update()
		catWindowWidth = self.edit_catwindow.winfo_width()
		catWindowHeight = self.edit_catwindow.winfo_height()
		self.edit_catwindow.minsize(catWindowWidth,catWindowHeight)

		#buttons move when window is sized vertically
		self.edit_catwindow.rowconfigure(1,weight=1)

		#when the window is closed, the current categories list is passed to onWindowClose()
		self.edit_catwindow.protocol('WM_DELETE_WINDOW', lambda: self.onWindowClose(categories))

	def edit_expense(self, event=None):
		#handles double-clicking headers or empty-areas that won't populate selections
		if event and not self.tree.identify_row(event.y):
			return
			
		#Gets selected item and validates. Edit only allows single selection
		selected_items = self.tree.selection()
		if not selected_items:
			messagebox.showwarning("Warning", "Please select a valid expense to edit.")
			return
		if len(selected_items) > 1:
			messagebox.showerror("Error", "Please select only one expense to edit.")
			return
		
		rightPad = 20

		#Gets the values of the selected item
		item_id = selected_items[0]
		row_index = self.tree.index(item_id)
		current_expense = self.expenses[row_index]
		#Creates a new window for the edit dialog
		edit_window = tk.Toplevel(self.root)
		edit_window.title("Edit Expense")
		
		edit_window.transient(self.root)
		#IMPORTANT WAIT - necessary so window is drawn before grabbing focus which will cause error
		edit_window.wait_visibility()
		edit_window.grab_set()
		edit_window.resizable(False, False)

		#build UI in the dialog window
		date_entry = tk.Entry(edit_window, bd=1)
		date_entry.insert(0, current_expense.date)

		desc_entry = tk.Entry(edit_window, bd=1)
		desc_entry.insert(0, current_expense.description)

		amount_entry = tk.Entry(edit_window, bd=1)
		amount_entry.insert(0, f"{current_expense.amount:.2f}")

		category_combobox = ttk.Combobox(edit_window, values=options)
		category_combobox.set(current_expense.category)

		tk.Label(edit_window, text="Description").grid(row=0, column=0, sticky=tk.W)
		desc_entry.grid(row=0, column=1, sticky=tk.W)

		tk.Label(edit_window, text="Amount").grid(row=1, column=0, sticky=tk.W)
		amount_entry.grid(row=1, column=1, sticky=tk.W)

		tk.Label(edit_window, text="Category").grid(row=2, column=0, sticky=tk.W)
		category_combobox.grid(row=2, column=1, sticky=tk.W)

		tk.Label(edit_window, text="Date").grid(row=3, column=0, sticky=tk.W)
		date_entry.grid(row=3, column=1, sticky=tk.W)

		#handler to save_changes and update the entry
		def save_changes():
			new_description = desc_entry.get().strip()
			new_amount = amount_entry.get().strip()
			new_category = category_combobox.get().strip()
			new_date = self.validate_date(date_entry.get().strip(), parent=edit_window)

			if new_date is None:
				return

			if not new_description or not new_amount or not new_category:
				messagebox.showerror("Error", "All fields must be filled out.", parent=edit_window)
				return

			try:
				new_amount = float(new_amount)
			except ValueError:
				messagebox.showerror("Error", "Amount must be a number.", parent=edit_window)
				return

			if new_amount <= 0:
				messagebox.showerror("Error", "Amount must be greater than zero.", parent=edit_window)
				return

			entryExists = any(entry == new_category for entry in options)
			if not entryExists:
				options.append(new_category)
				self.category_combobox['values'] = options
				with open("categories.json", "w") as newData:
					json.dump(options, newData)

			current_expense.date = new_date
			current_expense.description = new_description
			current_expense.amount = new_amount
			current_expense.category = new_category

			self.tree.item(item_id, values=(new_date, new_description, f"${new_amount:.2f}", new_category))
			self.save_data()
			edit_window.destroy()

		#finishes initializing edit_button UI with save/cancel buttons and binds the enter and escape keys to the save_changes and edit_window.destroy functions respectively
		cancel_button = tk.Button(edit_window, text="Cancel", command=edit_window.destroy)
		save_button = tk.Button(edit_window, text="Save", command=save_changes)
		edit_window.bind('<Return>', (lambda e, save_button=save_button: save_button.invoke()))
		edit_window.bind('<Escape>', lambda e: edit_window.destroy())
		save_button.grid(row=4, column=1, sticky=tk.W, padx=(0,rightPad))
		cancel_button.grid(row=4, column=0, sticky=tk.E, padx=(rightPad, 0))
		desc_entry.focus_set()


    
	def delete_expense(self):
		selected_items = self.tree.selection()
		#add validation for at least one item is selected
		if not selected_items:
			messagebox.showwarning("Warning", "Please select a valid expense to delete.")
			return

		# Figures out the row index of each of the selected item(s)
		item_indices_to_delete = []
		for item_id in selected_items:
			row_index = self.tree.index(item_id)
			item_indices_to_delete.append(row_index)

		# this reverses the order of the items_to_delete list so that when items are deleted from the list, the indices of the remaining items are not affected. 
		# VERY IMPORTANT STEP!!!
		item_indices_to_delete.sort(reverse=True)

		# delete from the data list, which is separate from the treeview table
		for item in item_indices_to_delete:
			# add the deleted expense to the deleted_expenses list before deleting
			self.deleted_expenses.append(self.expenses[item])
			del self.expenses[item]

		# delete visually from the treeview table
		for i in selected_items:
			self.tree.delete(i)

		self.save_data()

		# disable delete button after deleting items
		self.delete_button.config(state=tk.DISABLED)
		self.edit_button.config(state=tk.DISABLED)
		self.update_button_states()

	def restore_selected(self, event=None):
		#if there is an event, checks to ensure the event is targeting an actual row in the treeview table, and if not, it will return
		if event and not self.restore_window.tree.identify_row(event.y):
			return
		
		#gets the list of selected items
		selected_items = self.restore_window.tree.selection()
		if not selected_items:
			messagebox.showwarning("Warning", "Please select a valid expense to restore or select 'Cancel' to exit the restore window.", parent=self.restore_window)
			return
		
		to_restore = []
		#iterates through the list of selected items
		for item_id in selected_items:
			row_index = self.restore_window.tree.index(item_id)
			to_restore.append((row_index, item_id))
		
		# Similar to delete, sort reverse by index to prevent shifting on deleting
		to_restore.sort(reverse=True, key=lambda x: x[0])

		# adds the restored expense back into the main list and the main treeview table
		# also removes the item from the deleted_expenses list and the deleted expenses treeview table
		for row_index, item_id in to_restore:
			expense = self.deleted_expenses.pop(row_index)
			self.expenses.append(expense)
			self.tree.insert('', tk.END, values=(expense.date, expense.description, f"${expense.amount:.2f}", expense.category))
			self.restore_window.tree.delete(item_id)

		# save and update process similar to add_expense process
		self.save_data()
		self.update_button_states()

		self.restore_window.destroy()
		return

	def restore_expense(self):
		# creates the dialog window and sets it on top of the main window
		self.restore_window = tk.Toplevel(self.root)
		self.restore_window.title("Restore Expense")
		self.restore_window.transient(self.root)
		self.restore_window.wait_visibility()
		self.restore_window.grab_set()
		self.restore_window.resizable(False, False)

		# sets up restore and cancel buttons
		restore_button = tk.Button(self.restore_window, text="Restore Selected", command=self.restore_selected)
		cancel_button = tk.Button(self.restore_window, text="Cancel", command=self.restore_window.destroy)
		restore_button.grid(row=1, column=0, padx=10, pady=10)
		cancel_button.grid(row=1, column=1, padx=10, pady=10)

		# Sets up treeview for displaying recycle bin of deleted items
		self.restore_window.tree = ttk.Treeview(self.restore_window, columns=("Date", "Description", "Amount", "Category"), show="headings")
		self.restore_window.tree.heading("Date", text="Date")
		self.restore_window.tree.heading("Description", text="Description")
		self.restore_window.tree.heading("Amount", text="Amount")
		self.restore_window.tree.heading("Category", text="Category")
		self.restore_window.tree.grid(row=0, column=0, columnspan=2)

		# sets up bindings for double-click and escape
		self.restore_window.tree.bind('<Double-1>', self.restore_selected)
		self.restore_window.bind('<Escape>', lambda event: self.restore_window.destroy())

		# populates the treeview table similar to display_all_expenses
		for expense in self.deleted_expenses:
			self.restore_window.tree.insert('', tk.END, values=(expense.date, expense.description, f"${expense.amount:.2f}", expense.category))
		return

	def validate_date(self, user_input, parent=None):
		dt = str(user_input).strip()
		if not dt:
			return datetime.date.today().isoformat()
		
		try:
			parsed_date = datetime.datetime.strptime(dt, "%Y-%m-%d")
			if parsed_date.year < 1000:
				raise ValueError("Year must be 4 digits")
			return parsed_date.date().isoformat()
		except ValueError:
			messagebox.showerror("Error", "Date must be in YYYY-MM-DD format and be a valid calendar date.", parent=parent)
			return None
	
	# event handler for when the user selects an item in the treeview
	# will enable or disable the delete button based on whether there are items selected
	def on_tree_select(self, event=None):
		selected_items = self.tree.selection()
		num_selected_items = len(selected_items)
		if self.tree.selection():
			self.delete_button.config(state=tk.NORMAL)
		else:
			self.delete_button.config(state=tk.DISABLED)

		if num_selected_items == 1:
			self.edit_button.config(state=tk.NORMAL)
		else:
			self.edit_button.config(state=tk.DISABLED)

	# event handler for when there are no expenses to display
	# disable both summary and visualize buttons when there are no expenses
	# enables the restore button only if there are deleted expenses
	def update_button_states(self):
		if len(self.expenses) > 0:
			self.summary_button.config(state=tk.NORMAL)
			self.visualize_button.config(state=tk.NORMAL)
		else:
			self.summary_button.config(state=tk.DISABLED)
			self.visualize_button.config(state=tk.DISABLED)

		if len(self.deleted_expenses) > 0:
			self.restore_button.config(state=tk.NORMAL)
		else:
			self.restore_button.config(state=tk.DISABLED)

	def display_all_expenses(self):
		for expense in self.expenses:
			self.tree.insert('', tk.END, values=(expense.date, expense.description, f"${expense.amount:.2f}", expense.category))

	def get_category_totals(self):
		category_totals = {}
		for expense in self.expenses:
			if expense.category not in category_totals:
				category_totals[expense.category] = 0
			category_totals[expense.category] += expense.amount
		return category_totals

	def show_summary(self):
		if not self.expenses:
			messagebox.showwarning("Warning", "No expenses to display.")
			return

		category_totals = self.get_category_totals()
		summary_text = "\n".join([f"{category}: ${total:.2f}" for category, total in category_totals.items()])
		messagebox.showinfo("Expense Summary", summary_text)

	def visualize_spending(self):
		if not self.expenses:
			messagebox.showwarning("Warning", "No expenses to display.")
			return

		category_totals = self.get_category_totals()
		categories = list(category_totals.keys())
		totals = list(category_totals.values())
		plt.pie(totals, labels=categories, autopct='%1.1f%%')
		plt.title("Spending by Category")
		plt.show()

	def save_data(self):
		data = [{"date": e.date, "description": e.description, "amount": e.amount, "category": e.category} for e in self.expenses]
		with open("expenses.json", "w") as f:
			json.dump(data, f)

	def load_data(self):
		if os.path.exists("expenses.json"):
			with open("expenses.json", "r") as f:
				data = json.load(f)
				self.expenses = [Expense(d.get("date", "1970-01-01"), d["description"], d["amount"], d["category"]) for d in data]
		else:
			self.expenses = []

if __name__ == "__main__":
	root = tk.Tk()
	app = FinanceManagerApp(root)
	root.mainloop()